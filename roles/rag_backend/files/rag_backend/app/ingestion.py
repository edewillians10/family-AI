from pathlib import Path
from typing import Iterable, List, Tuple

from langchain.docstore.document import Document
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langdetect import LangDetectException, detect
from pypdf import PdfReader
from docx import Document as DocxDocument


SUPPORTED_EXTENSIONS = {".pdf", ".docx", ".txt"}


class DocumentIngestionAgent:
    def __init__(self, document_root: str, chunk_size: int = 1000, chunk_overlap: int = 150):
        self.document_root = Path(document_root)
        self.splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            separators=["\n\n", "\n", ". ", " ", ""],
        )

    def ingest_paths(self, paths: Iterable[str] | None) -> Tuple[List[Document], List[str]]:
        if paths:
            targets = []
            for path in paths:
                candidate = Path(path)
                if not candidate.is_absolute():
                    candidate = self.document_root / candidate
                targets.append(candidate)
        else:
            targets = list(self.document_root.rglob("*"))

        documents: List[Document] = []
        skipped: List[str] = []

        for target in targets:
            if target.is_dir():
                continue
            if not self._is_within_root(target):
                skipped.append(str(target))
                continue
            if target.suffix.lower() not in SUPPORTED_EXTENSIONS:
                skipped.append(str(target))
                continue

            text = self._read_file(target)
            if not text.strip():
                skipped.append(str(target))
                continue

            language = self._detect_language(text)
            metadata = {
                "source": str(target.relative_to(self.document_root)),
                "filename": target.name,
                "language": language,
            }

            for chunk in self.splitter.split_text(text):
                documents.append(Document(page_content=chunk, metadata=metadata))

        return documents, skipped

    def _is_within_root(self, path: Path) -> bool:
        try:
            path.resolve().relative_to(self.document_root.resolve())
            return True
        except ValueError:
            return False

    def _detect_language(self, text: str) -> str:
        try:
            detected = detect(text)
        except LangDetectException:
            return "unknown"
        if detected.startswith("pt"):
            return "pt"
        if detected.startswith("en"):
            return "en"
        return detected

    def _read_file(self, path: Path) -> str:
        if path.suffix.lower() == ".pdf":
            return self._read_pdf(path)
        if path.suffix.lower() == ".docx":
            return self._read_docx(path)
        return path.read_text(encoding="utf-8", errors="ignore")

    def _read_pdf(self, path: Path) -> str:
        reader = PdfReader(str(path))
        return "\n".join(page.extract_text() or "" for page in reader.pages)

    def _read_docx(self, path: Path) -> str:
        doc = DocxDocument(str(path))
        return "\n".join(paragraph.text for paragraph in doc.paragraphs)
