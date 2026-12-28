# WE Wiki — Complete Offline Training Edition V2

Private, authorized training project. Do not change its visibility to public or deploy it without company authorization. The reconstructed interface is for offline study and is not connected to WE's production systems.

## تشغيل الموقع

1. من زر **Code** اختار **Download ZIP** أو استخدم Git clone.
2. فك ضغط الريبو كاملاً. لا تحذف أي جزء في مجلد `archives/`.
3. على Windows، شغّل `launch-wiki.bat` (يحتاج Python 3). أو نفّذ `python restore.py` من مجلد الريبو.
4. الموقع الكامل يُستخرج تلقائيًا في `restored/WE-Wiki-Complete/index.html`. افتحه بعد انتهاء التحقق.

يمكن استخدام `python restore.py --verify-only` للتحقق من كل الأجزاء دون استخراج.

## What is stored

- Both original V2 ZIP archives, preserved byte-for-byte as 93 binary parts. **No content was removed or recompressed.**
- Total archive size: 675,758,000 bytes.
- The restoration script checks SHA-256 of every part, verifies both complete ZIP archive checksums, then extracts 15,556 files into one working folder. The original ZIP files are retained alongside the extracted files.
- The original V2 source audit verified 19,466 source archive entries, 8,674 unique source blobs, and 6,598 page texts. See `QA-RESULTS.json` for scope and limitations.
- Files larger than GitHub's normal per-file limit are available through the lossless split archives.
- `manifest.json` records every part's byte length, offset, SHA-256, Git blob SHA-1, and total archive SHA-256.

The split binaries are not pages to open individually. Restore the complete local wiki first so its navigation, images, search, articles, and preserved source documents have their expected relative paths.

## Contents and limitations

The site includes all successfully supplied source bytes. Exports that were empty or references to material not supplied cannot be reconstructed from absent content. Original databases are retained as bytes; they were not executed or parsed as databases. Nothing is published to GitHub Pages.
