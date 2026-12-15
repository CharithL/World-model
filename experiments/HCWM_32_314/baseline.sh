set -eu
cd base/contrast
g++ -std=c++17 -O3 -ffast-math -march=native -mprefer-vector-width=512 eval.cpp -o eval
for model in main/*.bin; do
 seed=$(basename "$model" .bin)
 for tag in stress after; do
  ext=eval
  if [ "$tag" = after ]; then ext=after; fi
  ./eval "$model" "$seed" "$tag" | cmp - "main/$seed.$ext"
 done
 echo "$seed verified"
done
