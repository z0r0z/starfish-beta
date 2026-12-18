cd "${1:-.}"   # the folder where the three ziren-review archives are unpacked and the exporter is built
EXP=$PWD/exporter/generator/target/release/examples/export_fixture
D=/tmp/pvcase; rm -rf $D; mkdir -p $D
for f in verifier/fixture/*; do [ "$(basename $f)" = public_values.bin ] || ln -s "$PWD/$f" $D/; done
cp verifier/fixture/public_values.bin $D/public_values.bin
echo "honest: $($EXP verify-packet $D verifier/fixture/raw.bin --derived 2>&1 | tail -1 | cut -c1-80)"
acc=0; rej=0; other=0; t0=$(date +%s)
for i in $LIST; do
  python3 -I -c "
import sys
b=bytearray(open('verifier/fixture/public_values.bin','rb').read()); b[8+$i]^=1; open('$D/public_values.bin','wb').write(b)"
  r=$($EXP verify-packet $D verifier/fixture/raw.bin --derived 2>&1 | tail -1)
  case "$r" in native-accepted*) acc=$((acc+1)); echo "ACCEPTED at byte $i";; native-rejected*) rej=$((rej+1)); last="$r";; *) other=$((other+1)); echo "other at $i: ${r:0:120}";; esac
done
echo "cases=$(echo $LIST | wc -w) accepted=$acc rejected=$rej other=$other secs=$(( $(date +%s)-t0 ))"
echo "last reason: ${last:0:160}"
