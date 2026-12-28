#!/bin/sh
# Copia de seguridad de los arboles de trabajo de /tmp (el Mac los borra al reiniciar) en build/copias, que no va a git.
# Recuperar uno: git clone build/copias/NOMBRE.bundle /tmp/NOMBRE   y despues, si existe, git apply NOMBRE.sin_guardar.patch
cd "$(dirname "$0")/.."; D=$PWD/build/copias; mkdir -p "$D"
for d in /tmp/gta_base4 /tmp/gta_base5 /tmp/gta_base6 /tmp/gta_base7 /tmp/gta_p3 /tmp/gta_espacio /tmp/gta_escenas /tmp/gta_esc_a /tmp/gta_esc_b /tmp/gta_esc_c /tmp/gta_carretera2 /tmp/gta_combate /tmp/gta_musfondo /tmp/gta_mus/final /tmp/gta_guion /tmp/gta_mision /tmp/gta_fuzz /tmp/gta_ahorro /tmp/gta_masivas /tmp/gta_figuras /tmp/gta_base7 /tmp/gta_f_juego /tmp/gta_f_masivas /tmp/gta_f_carga /tmp/gta_f_vista /tmp/gta_f_valida; do
 [ -d "$d/.git" ] || continue; n=$(echo "$d" | sed 's#/tmp/##;s#/#_#g')
 git -C "$d" bundle create "$D/$n.nuevo" --all >/dev/null 2>&1 && mv "$D/$n.nuevo" "$D/$n.bundle" || echo "FALLA $n"
 git -C "$d" diff HEAD > "$D/$n.sin_guardar.patch"; [ -s "$D/$n.sin_guardar.patch" ] || rm "$D/$n.sin_guardar.patch"
done
[ -d /tmp/gta_final.git ] && git -C /tmp/gta_final.git bundle create "$D/gta_final.nuevo" --all >/dev/null 2>&1 && mv "$D/gta_final.nuevo" "$D/gta_final.bundle"
ls -la "$D" | awk 'NR>3{print $5,$9}'
