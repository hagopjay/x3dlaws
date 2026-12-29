# babylon.sh INDIR OUTDIR
exec node "$(dirname "$0")/draw.mjs" babylon "$1" "$2"
