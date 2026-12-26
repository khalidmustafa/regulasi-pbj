#!/bin/bash
# Memindahkan PDF dari cabang sementara ke hosting. Hanya menambah berkas; aman dijalankan berulang.
SHA="$1"; TUJUAN="$HOME/domains/berkas.pengadaan.id/public_html/regulasi"; K="$HOME/kirim-pdf"
RAW="https://raw.githubusercontent.com/khalidmustafa/regulasi-pbj/$SHA"
mkdir -p "$K"; cd "$K" || exit 1
exec 9>kunci; flock -n 9 || exit 0
grep -q "^SELESAI-2 " log.txt 2>/dev/null && exit 0
[ -d "$TUJUAN" ] || { echo "GAGAL: folder tujuan tidak ada" >> log.txt; exit 1; }
curl -fsS --retry 3 -o SUMS-2 "$RAW/SHA256SUMS" || exit 1
n=0; g=0
while read -r h f; do
  if [ "$(sha256sum "$TUJUAN/$f" 2>/dev/null | cut -d' ' -f1)" != "$h" ]; then
    curl -fsS --retry 3 -o sementara "$RAW/$f" && [ "$(sha256sum sementara | cut -d' ' -f1)" = "$h" ] \
      && chmod 644 sementara && mv sementara "$TUJUAN/$f" || { g=$((g+1)); echo "GAGAL $f" >> log.txt; continue; }
  fi
  n=$((n+1))
done < SUMS-2
echo "$(date '+%F %T') cocok $n, gagal $g" >> log.txt
[ "$g" = 0 ] && echo "SELESAI-2 $n berkas" >> log.txt
