# wgpu.sh INDIR OUTDIR : any engine with a command line can be called like this. X3D_VIEW names the program.
export VIEW=${X3D_VIEW:-x3d-view} OUT=$2; mkdir -p "$2"
one(){ o=$OUT/$(basename "$1" .x3d); [ -f "$o.png" ] && return; T=0; case $o in *_t) T=1.5;; esac   # a name ending in _t holds a clock
 "$VIEW" render "$1" -o "$o.png" --size 240x240 --time $T > "$o.log" 2>&1 || echo failed >> "$o.log"; }
export -f one; ls "$1"/*.x3d | xargs -P "${J:-2}" -I{} bash -c 'one "$1"' _ {}
