import { useEffect, useState } from "react";

import { authenticatedImage } from "../api/client";
import { useTranslation } from "react-i18next";

export function ProtectedImage({ path, token, alt, unavailableLabel }: { path: string; token: string; alt: string; unavailableLabel?: string }) {
  const { t } = useTranslation();
  const [url, setUrl] = useState<string | null>(null);
  useEffect(() => {
    let objectUrl: string | undefined;
    void authenticatedImage(path, token).then((blob) => { objectUrl = URL.createObjectURL(blob); setUrl(objectUrl); }).catch(() => setUrl(null));
    return () => { if (objectUrl) URL.revokeObjectURL(objectUrl); };
  }, [path, token]);
  return url ? <img className="meter-image" src={url} alt={alt} /> : <span className="image-unavailable">{unavailableLabel ?? t("common.imageUnavailable")}</span>;
}
