"""Synchronous notebook DAG invalidation; execution state never grants data rights."""

from collections.abc import Callable
from typing import Any

PARENTS = {
    "environment": (),
    "drive": ("environment",),
    "folders": ("drive",),
    "preflight": ("folders",),
    "download": ("preflight",),
    "integrity": ("download",),
    "extraction": ("integrity",),
    "audit": ("extraction",),
    "annotations": ("audit",),
    "quality": ("annotations",),
    "viewer": ("quality",),
    "report": ("quality",),
}


ERROR_HELP = {
    "INPUT_MISSING": "Incoming arşivi bulunamadı; Drive yüklemesini tamamlayın.",
    "OUTPUT_EXISTS": "Hedef mevcut; üzerine yazılmaz, yeni çalıştırma kullanın.",
    "ACCESS_DENIED": "Dosya erişimi reddedildi; kullanıcı Drive erişimini kontrol etsin.",
    "ARCHIVE_INVALID": "Geçerli ZIP değil veya CRC bozuk; resmî dosyayı kontrol edin.",
    "INPUT_TYPE": "Normal dosya gerekli; link veya özel dosya kabul edilmez.",
    "SIZE_LIMIT": "Boş dosya veya pilot boyut sınırı aşıldı.",
    "SOURCE_CHANGED": "Aktarım sırasında kaynak değişti; tamamlanmış yüklemeyle tekrar deneyin.",
    "SCOPE_REVIEW": "İzin/tarihçe veya manuel aktarım kararı doğrulanamadı.",
    "VALIDATION_FAILED": "Bütünlük, yol veya güvenli çıkarma kontrolü başarısız.",
    "FILESYSTEM_IO": "Dosya sistemi veya kota hatası; özel yollar gösterilmedi.",
    "PREREQUISITE_NOT_READY": "Önceki hücrenin PASS sonucunu tamamlayın.",
    "STEP_FAILED": "Aşama tamamlanmadı; özel hata ayrıntıları gösterilmedi.",
}


class InspectionStop(Exception):
    def __init__(self, category: str) -> None:
        self.category = category if category in ERROR_HELP else "STEP_FAILED"
        super().__init__(self.category)


def stop_category(error: Exception) -> str:
    from zipfile import BadZipFile

    from scripts.ingestion import IngestionError
    from scripts.registry_validation import RegistryError

    if isinstance(error, InspectionStop):
        return error.category
    for kind, category in (
        (FileNotFoundError, "INPUT_MISSING"),
        (FileExistsError, "OUTPUT_EXISTS"),
        (PermissionError, "ACCESS_DENIED"),
        (BadZipFile, "ARCHIVE_INVALID"),
        (RegistryError, "SCOPE_REVIEW"),
        (IngestionError, "VALIDATION_FAILED"),
        (OSError, "FILESYSTEM_IO"),
    ):
        if isinstance(error, kind):
            return category
    return "STEP_FAILED"


class InspectionSession:
    def __init__(self) -> None:
        self.state = dict.fromkeys(PARENTS, False)
        self.values: dict[str, Any] = {}
        self.errors: dict[str, str] = {}

    def invalidate(self, name: str) -> None:
        if name not in PARENTS:
            raise ValueError("Unknown inspection step.")
        affected = {name}
        while True:
            expanded = affected | {
                step for step, parents in PARENTS.items() if affected.intersection(parents)
            }
            if expanded == affected:
                break
            affected = expanded
        for step in affected:
            self.state[step] = False
            self.values.pop(step, None)
            self.errors.pop(step, None)

    def run(self, name: str, function: Callable[[], Any]) -> bool:
        self.invalidate(name)
        if not all(self.state[parent] for parent in PARENTS[name]):
            self.errors[name] = "PREREQUISITE_NOT_READY"
            return False
        try:
            result = function()
        except Exception as error:
            self.errors[name] = stop_category(error)
            # Fixed categories only; never expose exception text.
            return False
        self.values[name] = result
        self.state[name] = True
        return True
