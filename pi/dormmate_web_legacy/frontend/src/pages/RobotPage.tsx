import { type CSSProperties, useCallback, useEffect, useState } from "react";
import { useTranslation } from "react-i18next";

import { ApiError, robotApi } from "../api/client";
import type { MissionMeter, MissionState, MissionStatus } from "../api/types";
import { useAuth } from "../auth/AuthContext";
import { Notice } from "../components/Notice";
import { LoadingState } from "../components/PageState";
import { ProtectedImage } from "../components/ProtectedImage";

/** Meters 1-3 are water, 4-6 electricity, read in order (engineering_project/FACTS.md). */
const METER_KINDS: MissionMeter["kind"][] = ["water", "water", "water", "electricity", "electricity", "electricity"];
/** Below this the robot will not start (doc 20 §4 INIT: battery > 10.5 V). */
const LOW_BATTERY_V = 10.5;
/** No new snapshot for this long means the phone lost the robot's Wi-Fi. */
const STALE_AFTER_S = 10;
const POLL_MS = 2000;

type Tone = "idle" | "running" | "waiting" | "stopped" | "fault" | "done";
type Action = "start" | "stop";

const RUNNING: MissionState[] = ["PERIMETER", "METER_STOP", "SWEEP", "ROW_END"];

function toneFor(state: MissionState | null): Tone {
  if (state === null || state === "INIT" || state === "READY") return "idle";
  if (RUNNING.includes(state)) return "running";
  if (state === "OBSTACLE_WAIT") return "waiting";
  if (state === "STOPPED") return "stopped";
  if (state === "FAULT") return "fault";
  return "done";
}

/** Points on the schematic map: tape corner, then the stop in front of each meter. */
const TAPE_START: [number, number] = [44, 216];
const METER_STOPS: [number, number][] = [[96, 216], [156, 216], [216, 216], [302, 176], [302, 126], [302, 76]];
const METER_PINS: [number, number][] = [[96, 240], [156, 240], [216, 240], [326, 176], [326, 126], [326, 76]];

function robotPoint(state: MissionState | null, current: number | null, readCount: number): [number, number] {
  if (state === "DONE" || state === "SWEEP" || state === "ROW_END" || state === "INIT" || state === "READY") return TAPE_START;
  const target = current ?? Math.min(readCount + 1, 6);
  const stop = METER_STOPS[target - 1];
  if (state === "METER_STOP") return stop;
  const before = target === 1 ? TAPE_START : METER_STOPS[target - 2];
  if (target === 4) return [285, 216];
  return [Math.round((before[0] + stop[0]) / 2), Math.round((before[1] + stop[1]) / 2)];
}

function routeTo(point: [number, number]): string {
  const path: [number, number][] = [TAPE_START];
  if (point[0] >= 302 && point[1] < 216) path.push([302, 216]);
  path.push(point);
  return path.map(([x, y], index) => `${index ? "L" : "M"}${x} ${y}`).join(" ");
}

function FieldMap({ meters, state, current }: { meters: MissionMeter[]; state: MissionState | null; current: number | null }) {
  const { t } = useTranslation();
  const readCount = meters.filter((meter) => meter.value !== null).length;
  const robot = robotPoint(state, current, readCount);
  const next = state === null || state === "DONE" ? null : current ?? (readCount < 6 ? readCount + 1 : null);
  return <figure className="field-map">
    <svg role="img" aria-label={t("mission.mapLabel", { count: readCount })} viewBox="0 0 346 262">
      <rect className="field-floor" x="8" y="8" width="330" height="246" rx="6" />
      <path className="field-tape" d="M44 216 H302 V44 H44 Z" />
      {state !== null && robot !== TAPE_START && <path className="field-route" d={routeTo(robot)} />}
      {METER_PINS.map(([x, y], index) => {
        const n = index + 1;
        const done = meters[index]?.value !== null;
        const kind = done ? "done" : n === next ? "next" : "todo";
        return <g key={n} className={`field-pin ${kind}`}><circle cx={x} cy={y} r="13" /><text x={x} y={y + 5}>{n}</text></g>;
      })}
      {state !== null && <g className="field-robot" transform={`translate(${robot[0] - 13} ${robot[1] - 13})`}><rect width="26" height="26" rx="6" /><path d="M8 13 h10 M14 8 l5 5 -5 5" /></g>}
    </svg>
    <figcaption>
      <span><i className="key done" />{t("mission.keyDone")}</span>
      <span><i className="key next" />{t("mission.keyNext")}</span>
      <span><i className="key tape" />{t("mission.keyTape")}</span>
      <span className="field-note">{t("mission.mapApprox")}</span>
    </figcaption>
  </figure>;
}

const REEL = "01234567890123456789".split("");

/** Meter-style digits. Each wheel rolls to its digit once, when the reading first appears. */
function Drums({ value }: { value: string }) {
  return <span className="drums" aria-hidden="true">{value.split("").map((char, index) => /\d/.test(char)
    ? <span key={index} className="drum"><span className="reel" style={{ "--n": 10 + Number(char), "--i": index } as CSSProperties}>{REEL.map((digit, slot) => <span key={slot}>{digit}</span>)}</span></span>
    : <span key={index} className="drum dot">{char}</span>)}</span>;
}

function secondsSince(iso: string | null, now: number): number | null {
  return iso ? Math.max(0, Math.round((now - new Date(iso).getTime()) / 1000)) : null;
}

export function RobotPage() {
  const { t } = useTranslation();
  const { token } = useAuth();
  const [mission, setMission] = useState<MissionStatus | null>(null);
  const [loadFailed, setLoadFailed] = useState(false);
  const [busy, setBusy] = useState<Action | null>(null);
  const [actionError, setActionError] = useState("");
  const [now, setNow] = useState(() => Date.now());

  const refresh = useCallback(async () => {
    if (!token) return;
    try { setMission(await robotApi.mission(token)); setLoadFailed(false); } catch { setLoadFailed(true); }
  }, [token]);

  useEffect(() => {
    void refresh();
    const poll = window.setInterval(() => void refresh(), POLL_MS);
    const clock = window.setInterval(() => setNow(Date.now()), 1000);
    return () => { window.clearInterval(poll); window.clearInterval(clock); };
  }, [refresh]);

  const act = async (action: Action) => {
    if (!token) return;
    setBusy(action); setActionError("");
    try { await (action === "start" ? robotApi.start(token) : robotApi.stop(token)); await refresh(); }
    catch (error) { setActionError(error instanceof ApiError && error.status === 409 ? t("mission.errorOffline") : t(action === "start" ? "mission.errorStart" : "mission.errorStop")); }
    finally { setBusy(null); }
  };

  if (!mission && !loadFailed) return <LoadingState />;

  const state = mission?.state ?? null;
  const tone = toneFor(state);
  const meters: MissionMeter[] = METER_KINDS.map((kind, index) => mission?.meters.find((meter) => meter.index === index + 1) ?? { index: index + 1, kind, value: null, image_url: null });
  const readCount = meters.filter((meter) => meter.value !== null).length;
  const current = state === null ? null : mission?.current_meter ?? (readCount < 6 ? readCount + 1 : null);
  const age = secondsSince(mission?.updated_at ?? null, now);
  const stale = state !== null && age !== null && age > STALE_AFTER_S;
  const piOnline = mission?.pi_connected ?? false;

  const headline = state === null ? t("mission.headNoData")
    : state === "INIT" ? t("mission.headInit")
    : state === "READY" ? t("mission.headReady")
    : state === "METER_STOP" ? t("mission.headReading", { n: current })
    : state === "PERIMETER" ? t("mission.headGoing", { n: current })
    : state === "SWEEP" || state === "ROW_END" ? t("mission.headSweep")
    : state === "OBSTACLE_WAIT" ? t("mission.headBlocked")
    : state === "STOPPED" ? t("mission.headStopped")
    : state === "FAULT" ? t("mission.headFault")
    : t("mission.headDone");
  const subline = state === null ? t("mission.subNoData")
    : state === "OBSTACLE_WAIT" ? t("mission.subBlocked")
    : state === "FAULT" ? (mission?.fault ? t("mission.subFaultWith", { reason: mission.fault }) : t("mission.subFault"))
    : state === "DONE" ? t("mission.subDone")
    : t("mission.subCount", { done: readCount, left: 6 - readCount });

  const showStop = tone === "running" || tone === "waiting";
  const primary: Action = showStop ? "stop" : "start";
  const primaryLabel = showStop ? t("mission.stop") : tone === "done" ? t("mission.startAgain") : tone === "stopped" || tone === "fault" ? t("mission.restart") : t("mission.start");
  const primaryHint = showStop ? t("mission.hintStop") : tone === "fault" ? t("mission.hintFault") : t("mission.hintStart");
  const primaryDisabled = busy !== null || (!showStop && (!piOnline || state === null || state === "INIT"));

  const battery = mission?.battery_v ?? null;
  const focusMeter = tone !== "done" && state !== null && current !== null ? meters[current - 1] : null;

  return <div className={`mission tone-${tone}`}>
    <section className="mission-top">
      <div className="mission-status">
        <header aria-live="polite">
          <h1 key={headline} className="swap">{headline}</h1>
          <p>{subline}</p>
        </header>
        <div className="mission-action">
          <button className={`button mission-primary ${primary === "stop" ? "danger" : ""}`} disabled={primaryDisabled} onClick={() => void act(primary)}>{busy ? t("mission.sending") : primaryLabel}</button>
          <p className="helper">{!showStop && !piOnline ? t("mission.hintOffline") : primaryHint}</p>
        </div>
        {actionError && <Notice>{actionError}</Notice>}
        {loadFailed && <Notice>{t("mission.loadError")}</Notice>}
        {stale && <Notice tone="info">{t("mission.stale", { seconds: age })}</Notice>}
        <dl className="mission-facts">
          <div><dt>{t("mission.battery")}</dt><dd>{battery === null ? "-" : `${battery.toFixed(1)} V`}{battery !== null && battery < LOW_BATTERY_V && <span className="fact-warn">{t("mission.batteryLow")}</span>}</dd></div>
          <div><dt>{t("mission.updated")}</dt><dd>{age === null ? "-" : t("mission.secondsAgo", { seconds: age })}</dd></div>
        </dl>
      </div>
      <FieldMap meters={meters} state={state} current={current} />
    </section>

    {focusMeter && <section className="mission-focus" aria-label={t("mission.focusLabel")}>
      <p>{state === "METER_STOP" ? t("mission.focusReading") : tone === "running" ? t("mission.focusGoing") : t("mission.focusNext")}</p>
      <h2>{t("mission.meterName", { n: focusMeter.index, kind: t(`mission.kind.${focusMeter.kind}`) })}</h2>
      <span className="drums empty" aria-hidden="true">{[0, 1, 2, 3].map((slot) => <span key={slot} className="drum" />)}</span>
      <p className="helper">{t("mission.focusHelp")}</p>
    </section>}

    <section className="mission-ledger" aria-label={t("mission.ledger")}>
      <div className="ledger-head"><h2>{t("mission.ledger")}</h2><span>{t("mission.readOf", { done: readCount })}</span></div>
      <ol>
        {meters.map((meter) => {
          const done = meter.value !== null;
          return <li key={meter.index} className={done ? "done" : ""}>
            <div className="ledger-row">
              <span className="ledger-name">{t("mission.meterName", { n: meter.index, kind: t(`mission.kind.${meter.kind}`) })}</span>
              {done && meter.image_url && token
                ? <ProtectedImage path={meter.image_url} token={token} alt={t("mission.photoOf", { n: meter.index })} unavailableLabel={t("mission.noPhoto")} />
                : !done && <span className="ledger-note">{meter.index === current && tone !== "done" ? t("mission.next") : t("mission.notYet")}</span>}
            </div>
            {done && meter.value && <p className="ledger-value"><Drums value={meter.value} /><span className="sr-only">{meter.value}</span><span className="unit">{t(`mission.unit.${meter.kind}`)}</span></p>}
          </li>;
        })}
      </ol>
    </section>

    <p className="mission-footnote">{t("mission.footnote")}</p>
  </div>;
}
