# MP3_AutoTagger
# Autor: Ethan-41

#When adding updates to the code, you must always:
#Recompile the executable using Windows PowerShell
#Navigate to the target directory
#Code lines:
#Set-ExecutionPolicy -Scope Process Bypass
#.\.venv\Scripts\Activate.ps1
#pyinstaller --onefile --windowed --clean --icon="MP3_AutoTagger.ico" --add-data="MP3_AutoTagger.ico;." --collect-all odf --collect-all mutagen --collect-all pandas --exclude-module pandas.tests --hidden-import pandas._libs.tslibs.base --hidden-import tkinter MP3_AutoTagger.py
#This generates a new executable from the updated code

import base64
import json
import locale
import re
import shutil
import sys
import threading
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk
import unicodedata
from typing import Any

import mutagen
import pandas as pd
from mutagen.flac import FLAC, Picture
from mutagen.id3 import (
    APIC,
    ID3,
    TALB,
    TCON,
    TDRC,
    TIT2,
    TPE1,
    TPE2,
    TPOS,
    TRCK,
    TYER,
    ID3NoHeaderError,
)
from mutagen.mp3 import MP3
from mutagen.mp4 import MP4, MP4Cover
from mutagen.oggopus import OggOpus
from mutagen.oggvorbis import OggVorbis
from mutagen.wave import WAVE


AUDIO_EXTENSIONS = {".mp3", ".flac", ".m4a", ".aac", ".ogg", ".opus", ".wav"}

COLUMNS = [
    "title",
    "artist",
    "album_artist",
    "album",
    "year",
    "genre",
    "track",
    "disc",
    "cover",
]

COLUMN_LABELS = {
    "title": "Title",
    "artist": "Artist",
    "album_artist": "Album Artist",
    "album": "Album",
    "year": "Year",
    "genre": "Genre",
    "track": "Track Number",
    "disc": "Disc Number",
    "cover": "Cover",
}

LANGUAGE_NAMES = {
    "en": "English",
    "fr": "Français",
    "ko": "한국어",
    "el": "Ελληνικά",
    "es": "Español",
}

TRANSLATIONS = {
    "en": {
        "window_title": "MP3_AutoTagger – Audio metadata editor",
        "language": "Language",
        "audio_folder": "Audio folder:",
        "cover_folder": "Cover folder:",
        "choose": "Choose...",
        "add_row": "+ Add row",
        "delete_row": "Delete row",
        "delete_all": "Delete all",
        "import_ods": "Import .ods",
        "save": "Save",
        "undo": "↶ Undo (Ctrl+Z)",
        "filename": "File name",
        "title_exact": "Exact title",
        "track_title": "01 Title",
        "process": "Process",
        "log": "Log",
        "saved": "Saved to {name}.",
        "loaded": "{count} row(s) loaded from {name}.",
        "delete_row_title": "Delete row",
        "delete_row_confirm": "Do you want to delete the selected row?",
        "delete_all_title": "Delete all rows",
        "delete_all_confirm": "Do you want to delete all rows?",
        "ods_file": "OpenDocument Spreadsheet files",
        "all_files": "All files",
        "import_error": "Import .ods error",
        "save_error": "Save error",
        "load_error": "Cannot load {name}: {error}",
        "no_data_title": "No data",
        "no_data": "Add or import at least one row with a title.",
        "folder_error_title": "Folder not found",
        "folder_error": "The folder does not exist: {folder}",
        "process_error": "Process error: {error}",
        "process_started": "Process started on: {folder}",
        "cover_missing": "  [!] Cover not found for '{title}': {path}",
        "cover": "Cover",
        "columns": {
            "title": "Title",
            "artist": "Artist",
            "album_artist": "Album Artist",
            "album": "Album",
            "year": "Year",
            "genre": "Genre",
            "track": "Track Number",
            "disc": "Disc Number",
            "cover": "Cover",
        },
    },
    "fr": {
        "window_title": "MP3_AutoTagger – Éditeur de métadonnées audio",
        "language": "Langue",
        "audio_folder": "Dossier audio :",
        "cover_folder": "Dossier pochettes :",
        "choose": "Choisir...",
        "add_row": "+ Ajouter ligne",
        "delete_row": "Supprimer ligne",
        "delete_all": "Tout supprimer",
        "import_ods": "Importer .ods",
        "save": "Sauvegarder",
        "undo": "↶ Retour (Ctrl+Z)",
        "filename": "Nom du fichier",
        "title_exact": "Titre exact",
        "track_title": "01 Titre",
        "process": "Process",
        "log": "Journal",
        "saved": "Sauvegardé dans {name}.",
        "loaded": "{count} ligne(s) chargée(s) depuis {name}.",
        "delete_row_title": "Supprimer la ligne",
        "delete_row_confirm": "Voulez-vous supprimer la ligne sélectionnée ?",
        "delete_all_title": "Supprimer toutes les lignes",
        "delete_all_confirm": "Voulez-vous vraiment supprimer toutes les lignes du tableau ?",
        "ods_file": "Fichiers OpenDocument Spreadsheet",
        "all_files": "Tous les fichiers",
        "import_error": "Erreur import .ods",
        "save_error": "Erreur sauvegarde",
        "load_error": "Impossible de charger {name} : {error}",
        "no_data_title": "Aucune donnée",
        "no_data": "Ajoutez ou importez au moins une ligne avec un titre.",
        "folder_error_title": "Dossier introuvable",
        "folder_error": "Le dossier n'existe pas : {folder}",
        "process_error": "Erreur du traitement : {error}",
        "process_started": "Traitement démarré sur : {folder}",
        "cover_missing": "  [!] Pochette introuvable pour '{title}' : {path}",
        "cover": "Pochette",
        "columns": {
            "title": "Titre",
            "artist": "Artiste",
            "album_artist": "Artiste de l'album",
            "album": "Album",
            "year": "Année",
            "genre": "Genre",
            "track": "Numéro de piste",
            "disc": "Numéro de disque",
            "cover": "Pochette",
        },
    },
    "ko": {
        "window_title": "MP3_AutoTagger – 오디오 메타데이터 편집기",
        "language": "언어",
        "audio_folder": "오디오 폴더:",
        "cover_folder": "커버 폴더:",
        "choose": "선택...",
        "add_row": "+ 행 추가",
        "delete_row": "행 삭제",
        "delete_all": "모두 삭제",
        "import_ods": ".ods 가져오기",
        "save": "저장",
        "undo": "↶ 실행 취소 (Ctrl+Z)",
        "filename": "파일 이름",
        "title_exact": "정확한 제목",
        "track_title": "01 제목",
        "process": "처리",
        "log": "로그",
        "saved": "{name}에 저장되었습니다.",
        "loaded": "{name}에서 {count}개 행을 불러왔습니다.",
        "delete_row_title": "행 삭제",
        "delete_row_confirm": "선택한 행을 삭제하시겠습니까?",
        "delete_all_title": "모든 행 삭제",
        "delete_all_confirm": "표의 모든 행을 삭제하시겠습니까?",
        "ods_file": "OpenDocument 스프레드시트 파일",
        "all_files": "모든 파일",
        "import_error": ".ods 가져오기 오류",
        "save_error": "저장 오류",
        "load_error": "{name}을(를) 불러올 수 없습니다: {error}",
        "no_data_title": "데이터 없음",
        "no_data": "제목이 있는 행을 한 개 이상 추가하거나 가져오세요.",
        "folder_error_title": "폴더를 찾을 수 없음",
        "folder_error": "폴더가 존재하지 않습니다: {folder}",
        "process_error": "처리 오류: {error}",
        "process_started": "처리 시작: {folder}",
        "cover_missing": "  [!] '{title}'의 커버를 찾을 수 없습니다: {path}",
        "cover": "커버",
        "columns": {
            "title": "제목",
            "artist": "아티스트",
            "album_artist": "앨범 아티스트",
            "album": "앨범",
            "year": "연도",
            "genre": "장르",
            "track": "트랙 번호",
            "disc": "디스크 번호",
            "cover": "커버",
        },
    },
    "el": {
        "window_title": "MP3_AutoTagger – Επεξεργαστής μεταδεδομένων ήχου",
        "language": "Γλώσσα",
        "audio_folder": "Φάκελος ήχου:",
        "cover_folder": "Φάκελος εξωφύλλων:",
        "choose": "Επιλογή...",
        "add_row": "+ Προσθήκη γραμμής",
        "delete_row": "Διαγραφή γραμμής",
        "delete_all": "Διαγραφή όλων",
        "import_ods": "Εισαγωγή .ods",
        "save": "Αποθήκευση",
        "undo": "↶ Αναίρεση (Ctrl+Z)",
        "filename": "Όνομα αρχείου",
        "title_exact": "Ακριβής τίτλος",
        "track_title": "01 Τίτλος",
        "process": "Επεξεργασία",
        "log": "Καταγραφή",
        "saved": "Αποθηκεύτηκε στο {name}.",
        "loaded": "Φορτώθηκαν {count} γραμμές από το {name}.",
        "delete_row_title": "Διαγραφή γραμμής",
        "delete_row_confirm": "Θέλετε να διαγράψετε την επιλεγμένη γραμμή;",
        "delete_all_title": "Διαγραφή όλων",
        "delete_all_confirm": "Θέλετε να διαγράψετε όλες τις γραμμές του πίνακα;",
        "ods_file": "Αρχεία υπολογιστικού φύλλου OpenDocument",
        "all_files": "Όλα τα αρχεία",
        "import_error": "Σφάλμα εισαγωγής .ods",
        "save_error": "Σφάλμα αποθήκευσης",
        "load_error": "Δεν είναι δυνατή η φόρτωση του {name}: {error}",
        "no_data_title": "Δεν υπάρχουν δεδομένα",
        "no_data": "Προσθέστε ή εισάγετε τουλάχιστον μία γραμμή με τίτλο.",
        "folder_error_title": "Ο φάκελος δεν βρέθηκε",
        "folder_error": "Ο φάκελος δεν υπάρχει: {folder}",
        "process_error": "Σφάλμα επεξεργασίας: {error}",
        "process_started": "Η επεξεργασία ξεκίνησε στο: {folder}",
        "cover_missing": "  [!] Δεν βρέθηκε εξώφυλλο για '{title}': {path}",
        "cover": "Εξώφυλλο",
        "columns": {
            "title": "Τίτλος",
            "artist": "Καλλιτέχνης",
            "album_artist": "Καλλιτέχνης άλμπουμ",
            "album": "Άλμπουμ",
            "year": "Έτος",
            "genre": "Είδος",
            "track": "Αριθμός κομματιού",
            "disc": "Αριθμός δίσκου",
            "cover": "Εξώφυλλο",
        },
    },
    "es": {
        "window_title": "MP3_AutoTagger – Editor de metadatos de audio",
        "language": "Idioma",
        "audio_folder": "Carpeta de audio:",
        "cover_folder": "Carpeta de portadas:",
        "choose": "Elegir...",
        "add_row": "+ Añadir fila",
        "delete_row": "Eliminar fila",
        "delete_all": "Eliminar todo",
        "import_ods": "Importar .ods",
        "save": "Guardar",
        "undo": "↶ Deshacer (Ctrl+Z)",
        "filename": "Nombre de archivo",
        "title_exact": "Título exacto",
        "track_title": "01 Título",
        "process": "Procesar",
        "log": "Registro",
        "saved": "Guardado en {name}.",
        "loaded": "Se cargaron {count} fila(s) desde {name}.",
        "delete_row_title": "Eliminar fila",
        "delete_row_confirm": "¿Quieres eliminar la fila seleccionada?",
        "delete_all_title": "Eliminar todas las filas",
        "delete_all_confirm": "¿Quieres eliminar todas las filas de la tabla?",
        "ods_file": "Archivos de hoja de cálculo OpenDocument",
        "all_files": "Todos los archivos",
        "import_error": "Error al importar .ods",
        "save_error": "Error al guardar",
        "load_error": "No se pudo cargar {name}: {error}",
        "no_data_title": "Sin datos",
        "no_data": "Añade o importa al menos una fila con un título.",
        "folder_error_title": "Carpeta no encontrada",
        "folder_error": "La carpeta no existe: {folder}",
        "process_error": "Error de procesamiento: {error}",
        "process_started": "Proceso iniciado en: {folder}",
        "cover_missing": "  [!] Portada no encontrada para '{title}': {path}",
        "cover": "Portada",
        "columns": {
            "title": "Título",
            "artist": "Artista",
            "album_artist": "Artista del álbum",
            "album": "Álbum",
            "year": "Año",
            "genre": "Género",
            "track": "Número de pista",
            "disc": "Número de disco",
            "cover": "Portada",
        },
    },
}

RENAME_MODE_EXACT = "exact"
RENAME_MODE_TRACK_TITLE = "track_title"


def detect_system_language() -> str:
    """Détecte une langue prise en charge à partir de l'appareil / du système."""
    candidates: list[str] = []

    try:
        locale.setlocale(locale.LC_ALL, "")
        loc_name = locale.getlocale()[0] or ""
        if loc_name:
            candidates.append(loc_name)
    except Exception:
        pass

    try:
        default_loc = locale.getdefaultlocale()[0] or ""  # type: ignore[attr-defined]
        if default_loc:
            candidates.append(default_loc)
    except Exception:
        pass

    if sys.platform.startswith("win"):
        try:
            import ctypes

            lang_id = ctypes.windll.kernel32.GetUserDefaultUILanguage()
            win_lang = locale.windows_locale.get(lang_id, "")
            if win_lang:
                candidates.append(win_lang)
        except Exception:
            pass

    for raw in candidates:
        prefix = str(raw).lower().replace("-", "_").split("_", 1)[0]
        if prefix in LANGUAGE_NAMES:
            return prefix

    return "en"


def get_app_base_dir() -> Path:
    """Retourne le dossier contenant l'exe (si packagé) ou le script Python."""
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent


def get_resource_path(relative_name: str) -> Path:
    """Retourne le chemin d'une ressource embarquée (ex. : mp3tagger.ico)."""
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        return Path(sys._MEIPASS) / relative_name
    return Path(__file__).resolve().parent / relative_name


def sanitize_path_component(name: str, fallback: str = "Unknown") -> str:
    """Nettoie un nom de dossier ou de fichier pour qu'il soit valide sous Windows/macOS/Linux."""
    cleaned = unicodedata.normalize("NFKC", str(name)).strip()
    cleaned = re.sub(r'[<>:"/\\|?*\x00-\x1f]', " ", cleaned)
    cleaned = re.sub(r"\s+", " ", cleaned).strip(" .")
    return cleaned if cleaned else fallback


def format_track_two_digits(track_str: str) -> str:
    """Formate le numéro de piste sur 2 chiffres si possible (ex: '1' -> '01', '12' -> '12')."""
    s = str(track_str).strip()
    m = re.match(r"^(\d+)", s)
    if m:
        return f"{int(m.group(1)):02d}"
    return s


def build_target_filename(meta: dict[str, Any], ext: str, rename_mode: str) -> str:
    """Construit le nom du fichier cible selon le mode choisi par l'utilisateur."""
    raw_title = str(meta.get("title", "")).strip() or "Unknown Title"
    safe_title = sanitize_path_component(raw_title, fallback="Unknown Title")
    clean_ext = ext.lower() if ext.startswith(".") else f".{ext.lower()}"

    if rename_mode == RENAME_MODE_TRACK_TITLE:
        prefix = format_track_two_digits(str(meta.get("track", "")))
        if prefix:
            safe_prefix = sanitize_path_component(prefix, fallback="")
            if safe_prefix:
                return f"{safe_prefix} {safe_title}{clean_ext}"

    return f"{safe_title}{clean_ext}"


def build_destination_path(base_folder: Path, meta: dict[str, Any], ext: str, rename_mode: str) -> Path:
    """Construit le chemin final unique : base_folder / Artiste / Album / Fichier.ext."""
    album_artists = meta.get("album_artists") or []
    track_artists = meta.get("artists") or []
    primary_artist = (
        album_artists[0]
        if album_artists
        else (track_artists[0] if track_artists else "Unknown Artist")
    )
    album_name = str(meta.get("album", "")).strip() or "Unknown Album"

    artist_dir = sanitize_path_component(primary_artist, fallback="Unknown Artist")
    album_dir = sanitize_path_component(album_name, fallback="Unknown Album")
    filename = build_target_filename(meta, ext, rename_mode)

    return base_folder / artist_dir / album_dir / filename


def get_unique_destination(dest_path: Path, source_path: Path) -> Path:
    """Évite d'écraser un autre fichier existant si deux morceaux ont exactement le même nom cible."""
    if dest_path.resolve() == source_path.resolve() or not dest_path.exists():
        return dest_path

    stem = dest_path.stem
    suffix = dest_path.suffix
    parent = dest_path.parent
    counter = 2
    while True:
        candidate = parent / f"{stem} ({counter}){suffix}"
        if not candidate.exists() or candidate.resolve() == source_path.resolve():
            return candidate
        counter += 1


def remove_empty_source_dirs(source_dir: Path, root_dir: Path) -> None:
    """Supprime les dossiers sources devenus vides, sans supprimer le dossier racine."""
    root_dir = root_dir.resolve()
    current = source_dir.resolve()

    while current != root_dir:
        try:
            if not current.is_relative_to(root_dir):
                break
            current.rmdir()
        except (OSError, ValueError):
            break
        current = current.parent


def strip_punctuation_and_spaces(text: str) -> str:
    """Nettoie les espaces superflus et la ponctuation périphérique (y compris tirets/interrogations)."""
    text = unicodedata.normalize("NFKC", text).lower()
    text = re.sub(r"[‐‑‒–—−~〜～]", "-", text)
    text = re.sub(r"[’‘`´ʼ]", "'", text)
    text = re.sub(r"^[\s\-‐–—?!.,…:;·•/\\|]+|[\s\-‐–—?!.,…:;·•/\\|]+$", "", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def split_segments(raw: str) -> set[str]:
    """
    Découpe un titre en segments pertinents :
- titre complet nettoyé
- chaque bloc entre (...) ou [...]
- titre sans (...) ni [...]
- parties séparées par ' / ', ' | ', ou ' - ' entouré d'espaces
    """
    raw_str = unicodedata.normalize("NFKC", str(raw)).strip()
    if not raw_str:
        return set()

    segments: set[str] = set()

    def add_seg(s: str) -> None:
        cleaned = strip_punctuation_and_spaces(s)
        if cleaned:
            segments.add(cleaned)

    add_seg(raw_str)

    for inner in re.findall(r"[\(\[]([^\]\)]+)[\)\]]", raw_str):
        add_seg(inner)

    no_brackets = re.sub(r"[\(\[][^\]\)]*[\)\]]", " ", raw_str)
    add_seg(no_brackets)

    for base in list(segments):
        for part in re.split(r"\s+(?:/|\||-)\s+", base):
            add_seg(part)

    return segments


def titles_match(candidate_titles: list[str], meta_title: str) -> bool:
    """Vérifie si l'un des titres candidats d'un fichier audio correspond au titre des métadonnées."""
    meta_segs = split_segments(meta_title)
    if not meta_segs:
        return False

    cand_segs: set[str] = set()
    for c in candidate_titles:
        cand_segs |= split_segments(c)

    if not cand_segs:
        return False

    if cand_segs & meta_segs:
        return True

    for a in cand_segs:
        for b in meta_segs:
            shorter, longer = (a, b) if len(a) <= len(b) else (b, a)
            has_cjk_or_hangul = bool(
                re.search(r"[\u1100-\u11ff\u3130-\u318f\uac00-\ud7af\u4e00-\u9fff]", shorter)
            )
            min_len = 2 if has_cjk_or_hangul else 4
            if len(shorter) >= min_len and shorter in longer:
                return True

    return False


def extract_audio_title_candidates(audio_path: Path) -> list[str]:
    """Extrait les titres candidats depuis le nom de fichier et les tags existants."""
    candidates: list[str] = []

    stem = audio_path.stem.strip()
    if stem:
        candidates.append(stem)
        no_num = re.sub(r"^\s*\d{1,3}\s*[-._)]\s*", "", stem).strip()
        if no_num and no_num not in candidates:
            candidates.append(no_num)
        if " - " in no_num:
            after_dash = no_num.split(" - ", 1)[1].strip()
            if after_dash and after_dash not in candidates:
                candidates.append(after_dash)

    try:
        audio = mutagen.File(audio_path, easy=True)
        if audio and audio.tags:
            for key in ("title", "TIT2", "\xa9nam"):
                if key in audio.tags and audio.tags[key]:
                    val = audio.tags[key]
                    tag_title = str(val[0] if isinstance(val, list) else val).strip()
                    if tag_title and tag_title not in candidates:
                        candidates.append(tag_title)
    except Exception:
        pass

    if audio_path.suffix.lower() in {".mp3", ".wav"}:
        try:
            id3_obj = ID3(audio_path)
            if "TIT2" in id3_obj:
                tag_val = str(id3_obj["TIT2"]).strip()
                if tag_val and tag_val not in candidates:
                    candidates.append(tag_val)
        except Exception:
            pass

    return candidates


def clean_cell(val: Any) -> str:
    """Nettoie une cellule issue d'un tableur ou d'une saisie."""
    if val is None or (isinstance(val, float) and pd.isna(val)) or pd.isna(val):
        return ""
    s = str(val).strip()
    if s.lower() in {"nan", "none", "nat"}:
        return ""
    return s


def clean_number(val: Any, default: str = "") -> str:
    """Convertit un numéro (piste, disque, année) sans '.0' parasite."""
    s = clean_cell(val)
    if not s:
        return default
    if re.fullmatch(r"\d+\.0+", s):
        return s.split(".", 1)[0]
    return s


def detect_mime(path: Path) -> str:
    """Retourne le type MIME selon l'extension."""
    ext = path.suffix.lower()
    if ext == ".png":
        return "image/png"
    if ext == ".webp":
        return "image/webp"
    if ext == ".gif":
        return "image/gif"
    return "image/jpeg"


def find_col(df: pd.DataFrame, keywords: list[str], fallback_index: int) -> str | None:
    """Trouve une colonne par mots-clés (insensible à la casse) ou par position."""
    cols = list(df.columns)
    lower_cols = {str(c).strip().lower(): c for c in cols}

    for kw in keywords:
        kw_low = kw.lower()
        if kw_low in lower_cols:
            return lower_cols[kw_low]
    for kw in keywords:
        kw_low = kw.lower()
        for c in cols:
            if kw_low in str(c).strip().lower():
                return c
    if 0 <= fallback_index < len(cols):
        return cols[fallback_index]
    return None


def load_rows_from_ods(ods_path: Path) -> list[dict[str, str]]:
    """Charge un fichier .ods et retourne une liste de lignes normalisées pour le tableau."""
    df = pd.read_excel(ods_path, engine="odf")
    df = df.dropna(how="all")

    col_title = find_col(df, ["titre", "title", "morceau", "track", "song", "name"], 0)
    col_artist = find_col(df, ["artiste", "artist", "artists", "interprète", "interprete"], 1)
    col_album_artist = find_col(df, ["album_artist", "album artist", "artiste de l'album", "albumartist"], 7)
    col_album = find_col(df, ["album", "single"], 2)
    col_year = find_col(df, ["année", "annee", "year", "date"], 3)
    col_genre = find_col(df, ["genre", "style"], 8)
    col_track = find_col(df, ["numéro", "numero", "track", "piste", "n°", "no", "#", "song_number"], 4)
    col_disc = find_col(df, ["disque", "disc", "cd", "volume", "disc_number"], 5)
    col_cover = find_col(df, ["pochette", "image", "cover", "artwork", "vignette", "fichier"], 6)

    rows: list[dict[str, str]] = []
    for _, row in df.iterrows():
        title = clean_cell(row[col_title]) if col_title is not None else ""
        if not title:
            continue
        rows.append(
            {
                "title": title,
                "artist": clean_cell(row[col_artist]) if col_artist is not None else "",
                "album_artist": clean_cell(row[col_album_artist]) if col_album_artist is not None else "",
                "album": clean_cell(row[col_album]) if col_album is not None else "",
                "year": clean_number(row[col_year]) if col_year is not None else "",
                "genre": clean_cell(row[col_genre]) if col_genre is not None else "",
                "track": clean_number(row[col_track]) if col_track is not None else "",
                "disc": clean_number(row[col_disc], default="1") if col_disc is not None else "1",
                "cover": clean_cell(row[col_cover]) if col_cover is not None else "",
            }
        )
    return rows


def build_metadata_entries(raw_rows: list[dict[str, str]]) -> list[dict[str, Any]]:
    """Transforme les lignes brutes du tableau en structures prêtes pour l'écriture des tags."""
    entries: list[dict[str, Any]] = []
    for r in raw_rows:
        title = clean_cell(r.get("title", ""))
        if not title:
            continue

        raw_artist = clean_cell(r.get("artist", ""))
        artists = [a.strip() for a in raw_artist.split(",") if a.strip()]

        raw_album_artist = clean_cell(r.get("album_artist", ""))
        album_artists = [a.strip() for a in raw_album_artist.split(",") if a.strip()]
        effective_album_artists = album_artists if album_artists else artists

        album = clean_cell(r.get("album", ""))
        year = clean_number(r.get("year", ""))
        genre = clean_cell(r.get("genre", ""))
        track = clean_number(r.get("track", ""))
        disc = clean_number(r.get("disc", ""), default="1") or "1"
        cover = clean_cell(r.get("cover", ""))

        entries.append(
            {
                "title": title,
                "artists": artists,
                "album": album,
                "album_artists": effective_album_artists,
                "year": year,
                "genre": genre,
                "track": track,
                "disc": disc,
                "cover": cover,
            }
        )
    return entries


def resolve_cover_path(cover_name: str, covers_dir: Path) -> Path | None:
    """Résout le chemin du fichier pochette dans covers_dir (insensible à la casse)."""
    if not cover_name:
        return None
    cover_path = covers_dir / cover_name
    if cover_path.exists() and cover_path.is_file():
        return cover_path
    if covers_dir.exists():
        for p in covers_dir.iterdir():
            if p.is_file() and p.name.lower() == cover_name.lower():
                return p
    return None


def _write_id3_tags(audio_path: Path, meta: dict[str, Any], cover_path: Path | None) -> None:
    """Écrit les tags ID3v2.3 sur un fichier MP3 ou WAVE."""
    if audio_path.suffix.lower() == ".wav":
        wav_file = WAVE(audio_path)
        if wav_file.tags is None:
            wav_file.add_tags()
        tags = wav_file.tags
    else:
        audio_mp3 = MP3(audio_path, ID3=ID3)
        if audio_mp3.tags is None:
            audio_mp3.add_tags()
        tags = audio_mp3.tags

    tags.delall("TIT2")
    tags.add(TIT2(encoding=3, text=[meta["title"]]))

    if meta["artists"]:
        tags.delall("TPE1")
        tags.add(TPE1(encoding=3, text=meta["artists"]))

    if meta["album"]:
        tags.delall("TALB")
        tags.add(TALB(encoding=3, text=[meta["album"]]))

    if meta.get("album_artists"):
        tags.delall("TPE2")
        tags.add(TPE2(encoding=3, text=meta["album_artists"]))

    if meta["year"]:
        tags.delall("TDRC")
        tags.delall("TYER")
        tags.add(TDRC(encoding=3, text=[meta["year"]]))
        if re.fullmatch(r"\d{4}", meta["year"]):
            tags.add(TYER(encoding=3, text=[meta["year"]]))

    if meta.get("genre"):
        tags.delall("TCON")
        tags.add(TCON(encoding=3, text=[meta["genre"]]))

    if meta["track"]:
        tags.delall("TRCK")
        tags.add(TRCK(encoding=3, text=[meta["track"]]))

    tags.delall("TPOS")
    tags.add(TPOS(encoding=3, text=[meta["disc"] or "1"]))

    if cover_path is not None:
        # Remplacer toutes les anciennes pochettes avant d'ajouter celle choisie.
        tags.delall("APIC")
        tags.add(
            APIC(
                encoding=3,
                mime=detect_mime(cover_path),
                type=3,
                desc="Cover",
                data=cover_path.read_bytes(),
            )
        )

    if audio_path.suffix.lower() == ".wav":
        wav_file.save()
    else:
        audio_mp3.save(v2_version=3)


def _write_mp4_tags(audio_path: Path, meta: dict[str, Any], cover_path: Path | None) -> None:
    """Écrit les tags MP4/M4A/AAC."""
    mp4 = MP4(audio_path)
    if mp4.tags is None:
        mp4.add_tags()

    mp4["\xa9nam"] = [meta["title"]]
    if meta["artists"]:
        mp4["\xa9ART"] = [", ".join(meta["artists"])]
    if meta.get("album_artists"):
        mp4["aART"] = [", ".join(meta["album_artists"])]
    if meta["album"]:
        mp4["\xa9alb"] = [meta["album"]]
    if meta["year"]:
        mp4["\xa9day"] = [meta["year"]]
    if meta.get("genre"):
        mp4["\xa9gen"] = [meta["genre"]]

    if meta["track"]:
        try:
            t_num = int(re.match(r"^\d+", str(meta["track"])).group(0))  # type: ignore[union-attr]
            mp4["trkn"] = [(t_num, 0)]
        except Exception:
            pass

    if meta.get("disc"):
        try:
            d_num = int(re.match(r"^\d+", str(meta["disc"])).group(0))  # type: ignore[union-attr]
            mp4["disk"] = [(d_num, 0)]
        except Exception:
            pass

    if cover_path is not None:
        ext = cover_path.suffix.lower()
        img_format = MP4Cover.FORMAT_PNG if ext == ".png" else MP4Cover.FORMAT_JPEG
        mp4.pop("covr", None)
        mp4["covr"] = [MP4Cover(cover_path.read_bytes(), imageformat=img_format)]

    mp4.save()


def _write_vorbis_tags(audio_path: Path, meta: dict[str, Any], cover_path: Path | None) -> None:
    """Écrit les tags Vorbis / FLAC (FLAC, OGG Vorbis, Ogg Opus)."""
    ext = audio_path.suffix.lower()
    if ext == ".flac":
        audio = FLAC(audio_path)
    elif ext == ".opus":
        audio = OggOpus(audio_path)
    else:
        audio = OggVorbis(audio_path)

    if audio.tags is None:
        audio.add_tags()

    audio["TITLE"] = [meta["title"]]
    if meta["artists"]:
        audio["ARTIST"] = meta["artists"]
    if meta.get("album_artists"):
        audio["ALBUMARTIST"] = meta["album_artists"]
    if meta["album"]:
        audio["ALBUM"] = [meta["album"]]
    if meta["year"]:
        audio["DATE"] = [meta["year"]]
    if meta.get("genre"):
        audio["GENRE"] = [meta["genre"]]
    if meta["track"]:
        audio["TRACKNUMBER"] = [meta["track"]]
    audio["DISCNUMBER"] = [meta["disc"] or "1"]

    if cover_path is not None:
        pic = Picture()
        pic.type = 3
        pic.mime = detect_mime(cover_path)
        pic.desc = "Cover"
        pic.data = cover_path.read_bytes()

        if ext == ".flac":
            audio.clear_pictures()
            audio.add_picture(pic)
        else:
            audio.pop("METADATA_BLOCK_PICTURE", None)
            encoded_pic = base64.b64encode(pic.write()).decode("ascii")
            audio["METADATA_BLOCK_PICTURE"] = [encoded_pic]

    audio.save()


def apply_metadata(audio_path: Path, meta: dict[str, Any], covers_dir: Path, log_fn: Any, t: dict[str, Any] | None = None) -> None:
    """Écrit les métadonnées selon le format du fichier audio."""
    texts = t or TRANSLATIONS["en"]
    cover_path = resolve_cover_path(meta.get("cover", ""), covers_dir)
    if meta.get("cover") and cover_path is None:
        log_fn(
            texts["cover_missing"].format(
                title=meta["title"],
                path=covers_dir / meta["cover"],
            )
        )

    ext = audio_path.suffix.lower()
    if ext in {".mp3", ".wav"}:
        _write_id3_tags(audio_path, meta, cover_path)
    elif ext in {".m4a", ".aac"}:
        _write_mp4_tags(audio_path, meta, cover_path)
    elif ext in {".flac", ".ogg", ".opus"}:
        _write_vorbis_tags(audio_path, meta, cover_path)
    else:
        generic = mutagen.File(audio_path, easy=True)
        if generic is not None:
            if generic.tags is None:
                generic.add_tags()
            generic["title"] = [meta["title"]]
            if meta["artists"]:
                generic["artist"] = meta["artists"]
            if meta["album"]:
                generic["album"] = [meta["album"]]
            if meta["year"]:
                generic["date"] = [meta["year"]]
            if meta.get("genre"):
                generic["genre"] = [meta["genre"]]
            if meta["track"]:
                generic["tracknumber"] = [meta["track"]]
            generic.save()


class MetadataApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.geometry("1220x720")
        self.root.minsize(980, 560)

        icon_path = get_resource_path("MP3_AutoTagger.ico")
        if icon_path.exists():
            try:
                self.root.iconbitmap(str(icon_path))
            except Exception:
                pass

        self.base_dir = get_app_base_dir()
        self.target_dir = self.base_dir
        self.covers_dir = self.base_dir
        self.store_path = self.base_dir / "metadata_data.json"
        self.edit_popup: tk.Entry | None = None
        self.undo_history: list[list[dict[str, str]]] = []
        self.rename_mode_var = tk.StringVar(value=RENAME_MODE_EXACT)

        # Toujours ouvrir selon la langue détectée sur l'appareil
        self.language_code = detect_system_language()
        self.language_var = tk.StringVar(value=LANGUAGE_NAMES[self.language_code])

        self._build_ui()
        self._load_initial_data()
        self._apply_language()
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)

    def _tr(self) -> dict[str, Any]:
        return TRANSLATIONS.get(self.language_code, TRANSLATIONS["en"])

    def _on_language_changed(self) -> None:
        selected_name = self.language_var.get()
        for code, name in LANGUAGE_NAMES.items():
            if name == selected_name:
                self.language_code = code
                self._apply_language()
                self._save_data(silent=True)
                break

    def _apply_language(self) -> None:
        t = self._tr()
        self.root.title(t["window_title"])
        self.audio_folder_label.config(text=t["audio_folder"])
        self.choose_dir_btn.config(text=t["choose"])
        self.cover_folder_label.config(text=t["cover_folder"])
        self.choose_covers_btn.config(text=t["choose"])
        self.language_label.config(text=t["language"])
        self.language_var.set(LANGUAGE_NAMES[self.language_code])

        self.add_row_btn.config(text=t["add_row"])
        self.delete_row_btn.config(text=t["delete_row"])
        self.delete_all_btn.config(text=t["delete_all"])
        self.import_ods_btn.config(text=t["import_ods"])
        self.save_btn.config(text=t["save"])
        self.undo_btn.config(text=t["undo"])

        self.rename_box.config(text=t["filename"])
        self.exact_title_radio.config(text=t["title_exact"])
        self.track_title_radio.config(text=t["track_title"])
        self.process_btn.config(text=t["process"])
        self.log_frame.config(text=t["log"])

        col_map = t.get("columns", COLUMN_LABELS)
        for col in COLUMNS:
            self.tree.heading(col, text=col_map.get(col, COLUMN_LABELS.get(col, col)))

    def _build_ui(self) -> None:
        top_frame = ttk.Frame(self.root, padding=10)
        top_frame.pack(fill=tk.X)

        self.audio_folder_label = ttk.Label(top_frame, text="")
        self.audio_folder_label.pack(side=tk.LEFT)
        self.dir_var = tk.StringVar(value=str(self.target_dir))
        ttk.Entry(top_frame, textvariable=self.dir_var, width=44).pack(
            side=tk.LEFT, padx=(6, 6), fill=tk.X, expand=True
        )
        self.choose_dir_btn = ttk.Button(top_frame, text="", command=self._choose_dir)
        self.choose_dir_btn.pack(side=tk.LEFT)

        self.cover_folder_label = ttk.Label(top_frame, text="")
        self.cover_folder_label.pack(side=tk.LEFT, padx=(12, 0))
        self.covers_dir_var = tk.StringVar(value=str(self.covers_dir))
        ttk.Entry(top_frame, textvariable=self.covers_dir_var, width=32).pack(
            side=tk.LEFT, padx=(6, 6), fill=tk.X, expand=True
        )
        self.choose_covers_btn = ttk.Button(top_frame, text="", command=self._choose_covers_dir)
        self.choose_covers_btn.pack(side=tk.LEFT)

        self.language_label = ttk.Label(top_frame, text="")
        self.language_label.pack(side=tk.LEFT, padx=(12, 4))
        self.language_combo = ttk.Combobox(
            top_frame,
            textvariable=self.language_var,
            values=list(LANGUAGE_NAMES.values()),
            state="readonly",
            width=12,
        )
        self.language_combo.pack(side=tk.LEFT)
        self.language_combo.bind("<<ComboboxSelected>>", lambda _e: self._on_language_changed())

        btn_frame = ttk.Frame(self.root, padding=(10, 0, 10, 8))
        btn_frame.pack(fill=tk.X)

        self.add_row_btn = ttk.Button(btn_frame, text="", command=self._add_row)
        self.add_row_btn.pack(side=tk.LEFT, padx=(0, 6))
        self.delete_row_btn = ttk.Button(btn_frame, text="", command=self._delete_selected_row)
        self.delete_row_btn.pack(side=tk.LEFT, padx=(0, 6))
        self.delete_all_btn = ttk.Button(btn_frame, text="", command=self._delete_all_rows)
        self.delete_all_btn.pack(side=tk.LEFT, padx=(0, 6))
        self.import_ods_btn = ttk.Button(btn_frame, text="", command=self._import_ods)
        self.import_ods_btn.pack(side=tk.LEFT, padx=(0, 6))
        self.save_btn = ttk.Button(btn_frame, text="", command=self._save_data)
        self.save_btn.pack(side=tk.LEFT, padx=(0, 14))
        self.undo_btn = ttk.Button(btn_frame, text="", command=self._undo)
        self.undo_btn.pack(side=tk.LEFT, padx=(0, 6))

        self.rename_box = ttk.LabelFrame(btn_frame, text="", padding=(8, 2))
        self.rename_box.pack(side=tk.LEFT, padx=(0, 10))
        self.exact_title_radio = ttk.Radiobutton(
            self.rename_box,
            text="",
            variable=self.rename_mode_var,
            value=RENAME_MODE_EXACT,
            command=lambda: self._save_data(silent=True),
        )
        self.exact_title_radio.pack(side=tk.LEFT, padx=(0, 8))
        self.track_title_radio = ttk.Radiobutton(
            self.rename_box,
            text="",
            variable=self.rename_mode_var,
            value=RENAME_MODE_TRACK_TITLE,
            command=lambda: self._save_data(silent=True),
        )
        self.track_title_radio.pack(side=tk.LEFT)

        self.process_btn = ttk.Button(btn_frame, text="", command=self._run_process)
        self.process_btn.pack(side=tk.RIGHT)

        table_frame = ttk.Frame(self.root, padding=(10, 0, 10, 8))
        table_frame.pack(fill=tk.BOTH, expand=True)

        self.tree = ttk.Treeview(table_frame, columns=COLUMNS, show="headings", selectmode="browse")
        widths = {
            "title": 190,
            "artist": 150,
            "album_artist": 140,
            "album": 160,
            "year": 70,
            "genre": 110,
            "track": 75,
            "disc": 75,
            "cover": 140,
        }
        for col in COLUMNS:
            self.tree.heading(col, text=COLUMN_LABELS[col])
            self.tree.column(col, width=widths.get(col, 110), anchor=tk.W)

        y_scroll = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.tree.yview)
        x_scroll = ttk.Scrollbar(table_frame, orient=tk.HORIZONTAL, command=self.tree.xview)
        self.tree.configure(yscrollcommand=y_scroll.set, xscrollcommand=x_scroll.set)

        self.tree.grid(row=0, column=0, sticky="nsew")
        y_scroll.grid(row=0, column=1, sticky="ns")
        x_scroll.grid(row=1, column=0, sticky="ew")
        table_frame.rowconfigure(0, weight=1)
        table_frame.columnconfigure(0, weight=1)

        self.tree.bind("<Double-1>", self._on_double_click)
        self.root.bind_all("<Control-z>", self._on_undo_shortcut)

        self.log_frame = ttk.LabelFrame(self.root, text="", padding=8)
        self.log_frame.pack(fill=tk.BOTH, padx=10, pady=(0, 10))
        log_frame = self.log_frame
        log_frame.configure(height=150)

        self.log_text = tk.Text(log_frame, height=7, state=tk.DISABLED, wrap=tk.WORD)
        self.log_text.pack(fill=tk.BOTH, expand=True)

        #Barre tout en bas avec TEXTE
        ttk.Label(
            self.root,
            text="[Created by: Ethan-41 | For: Kim Soso | Version: 1.0.0]",
            anchor=tk.E,
            padding=(10, 3),
        ).pack(side=tk.BOTTOM, fill=tk.X)
        ttk.Separator(self.root, orient=tk.HORIZONTAL).pack(side=tk.BOTTOM, fill=tk.X)

    def _log(self, message: str) -> None:
        def append() -> None:
            self.log_text.configure(state=tk.NORMAL)
            self.log_text.insert(tk.END, message + "\n")
            self.log_text.see(tk.END)
            self.log_text.configure(state=tk.DISABLED)

        self.root.after(0, append)

    def _choose_dir(self) -> None:
        selected = filedialog.askdirectory(initialdir=str(self.target_dir))
        if selected:
            self.target_dir = Path(selected)
            self.dir_var.set(str(self.target_dir))
            self._save_data(silent=True)

    def _choose_covers_dir(self) -> None:
        selected = filedialog.askdirectory(initialdir=str(self.covers_dir))
        if selected:
            self.covers_dir = Path(selected)
            self.covers_dir_var.set(str(self.covers_dir))
            self._save_data(silent=True)

    def _add_row(self) -> None:
        self._record_undo()
        values = ["" for _ in COLUMNS]
        values[COLUMNS.index("disc")] = "1"
        item_id = self.tree.insert("", tk.END, values=values)
        self.tree.selection_set(item_id)
        self.tree.see(item_id)

    def _delete_selected_row(self) -> None:
        selected = self.tree.selection()
        if selected:
            t = self._tr()
            if messagebox.askyesno(t["delete_row_title"], t["delete_row_confirm"]):
                self._record_undo()
                self.tree.delete(selected[0])

    def _delete_all_rows(self) -> None:
        item_ids = self.tree.get_children()
        if not item_ids:
            return
        t = self._tr()
        if messagebox.askyesno(t["delete_all_title"], t["delete_all_confirm"]):
            self._record_undo()
            self.tree.delete(*item_ids)

    def _record_undo(self) -> None:
        self.undo_history.append(self._collect_rows())

    def _undo(self) -> None:
        if not self.undo_history:
            return
        rows = self.undo_history.pop()
        self.tree.delete(*self.tree.get_children())
        for row in rows:
            self.tree.insert("", tk.END, values=[row.get(col, "") for col in COLUMNS])
        self._save_data(silent=True)

    def _on_undo_shortcut(self, _event: tk.Event) -> str:
        self._undo()
        return "break"

    def _import_ods(self) -> None:
        t = self._tr()
        file_path = filedialog.askopenfilename(
            filetypes=[(t["ods_file"], "*.ods"), (t["all_files"], "*.*")]
        )
        if not file_path:
            return
        try:
            rows = load_rows_from_ods(Path(file_path))
        except Exception as exc:
            messagebox.showerror(t["import_error"], str(exc))
            self._log(f"[!] {t['import_error']}: {exc}")
            return

        self._record_undo()
        for item_id in self.tree.get_children():
            self.tree.delete(item_id)

        for r in rows:
            self.tree.insert("", tk.END, values=[r.get(c, "") for c in COLUMNS])

        self._save_data(silent=True)
        self._log(t["loaded"].format(count=len(rows), name=Path(file_path).name))

    def _collect_rows(self) -> list[dict[str, str]]:
        rows: list[dict[str, str]] = []
        for item_id in self.tree.get_children():
            vals = self.tree.item(item_id, "values")
            rows.append({col: (str(vals[i]) if i < len(vals) else "") for i, col in enumerate(COLUMNS)})
        return rows

    def _save_data(self, silent: bool = False) -> None:
        t = self._tr()
        self.target_dir = Path(self.dir_var.get().strip() or str(self.base_dir))
        self.covers_dir = Path(self.covers_dir_var.get().strip() or str(self.base_dir))
        payload = {
            "target_dir": str(self.target_dir),
            "covers_dir": str(self.covers_dir),
            "rename_mode": self.rename_mode_var.get(),
            "rows": self._collect_rows(),
        }
        try:
            self.store_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
            if not silent:
                self._log(t["saved"].format(name=self.store_path.name))
        except Exception as exc:
            if not silent:
                messagebox.showerror(t["save_error"], str(exc))
            self._log(f"[!] {t['save_error']}: {exc}")

    def _load_initial_data(self) -> None:
        if not self.store_path.exists():
            return
        t = self._tr()
        try:
            data = json.loads(self.store_path.read_text(encoding="utf-8"))
            if isinstance(data, dict):
                saved_dir = data.get("target_dir")
                if saved_dir:
                    self.target_dir = Path(saved_dir)
                    self.dir_var.set(str(self.target_dir))
                saved_covers_dir = data.get("covers_dir")
                if saved_covers_dir:
                    self.covers_dir = Path(saved_covers_dir)
                    self.covers_dir_var.set(str(self.covers_dir))
                saved_mode = data.get("rename_mode")
                if saved_mode in {RENAME_MODE_EXACT, RENAME_MODE_TRACK_TITLE}:
                    self.rename_mode_var.set(saved_mode)
                for row in data.get("rows", []):
                    if isinstance(row, dict):
                        self.tree.insert("", tk.END, values=[clean_cell(row.get(c, "")) for c in COLUMNS])
        except Exception as exc:
            self._log(f"[!] {t['load_error'].format(name=self.store_path.name, error=exc)}")

    def _on_double_click(self, event: tk.Event) -> None:
        if self.edit_popup is not None:
            self.edit_popup.destroy()
            self.edit_popup = None

        region = self.tree.identify("region", event.x, event.y)
        if region != "cell":
            return

        row_id = self.tree.identify_row(event.y)
        col_id = self.tree.identify_column(event.x)
        if not row_id or not col_id:
            return

        col_index = int(col_id.replace("#", "")) - 1
        if col_index < 0 or col_index >= len(COLUMNS):
            return

        bbox = self.tree.bbox(row_id, col_id)
        if not bbox:
            return

        x, y, width, height = bbox
        current_values = list(self.tree.item(row_id, "values"))
        while len(current_values) < len(COLUMNS):
            current_values.append("")

        entry = tk.Entry(self.tree)
        entry.place(x=x, y=y, width=width, height=height)
        entry.insert(0, current_values[col_index])
        entry.select_range(0, tk.END)
        entry.focus_set()
        self.edit_popup = entry

        def commit_edit(_e: tk.Event | None = None) -> None:
            if self.edit_popup is None:
                return
            new_val = entry.get().strip()
            if new_val != current_values[col_index]:
                self._record_undo()
            current_values[col_index] = new_val
            self.tree.item(row_id, values=current_values)
            entry.destroy()
            self.edit_popup = None

        def cancel_edit(_e: tk.Event | None = None) -> None:
            if self.edit_popup is not None:
                entry.destroy()
                self.edit_popup = None

        entry.bind("<Return>", commit_edit)
        entry.bind("<Escape>", cancel_edit)
        entry.bind("<FocusOut>", commit_edit)

    def _run_process(self) -> None:
        t = self._tr()
        self._save_data(silent=True)
        raw_rows = self._collect_rows()
        entries = build_metadata_entries(raw_rows)
        if not entries:
            messagebox.showwarning(t["no_data_title"], t["no_data"])
            return

        folder = Path(self.dir_var.get().strip() or str(self.base_dir))
        if not folder.exists() or not folder.is_dir():
            messagebox.showerror(t["folder_error_title"], t["folder_error"].format(folder=folder))
            return

        rename_mode = self.rename_mode_var.get()
        covers_folder = Path(self.covers_dir_var.get().strip() or str(folder))
        self.process_btn.configure(state=tk.DISABLED)
        self._log(t["process_started"].format(folder=folder))

        def worker() -> None:
            try:
                audio_files = [
                    p
                    for p in folder.rglob("*")
                    if p.is_file() and p.suffix.lower() in AUDIO_EXTENSIONS
                ]
                for audio_path in audio_files:
                    candidates = extract_audio_title_candidates(audio_path)
                    matched_entry = next(
                        (m for m in entries if titles_match(candidates, m["title"])),
                        None,
                    )
                    if matched_entry is None:
                        continue

                    apply_metadata(audio_path, matched_entry, covers_folder, self._log, t=t)
                    dest_path = get_unique_destination(
                        build_destination_path(folder, matched_entry, audio_path.suffix, rename_mode),
                        audio_path,
                    )
                    dest_path.parent.mkdir(parents=True, exist_ok=True)
                    if dest_path.resolve() != audio_path.resolve():
                        source_dir = audio_path.parent
                        shutil.move(str(audio_path), str(dest_path))
                        remove_empty_source_dirs(source_dir, folder)
                    self._log(f"OK : {dest_path.name}")
            except Exception as exc:
                self._log(f"[!] {t['process_error'].format(error=exc)}")
            finally:
                self.root.after(0, lambda: self.process_btn.configure(state=tk.NORMAL))

        threading.Thread(target=worker, daemon=True).start()

    def _on_close(self) -> None:
        self._save_data(silent=True)
        self.root.destroy()


if __name__ == "__main__":
    root = tk.Tk()
    app = MetadataApp(root)
    root.mainloop()