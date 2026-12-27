# Pembuat karakter

`build.py` menyusun `character.glb` dari data CC0 dan gambar model sheet.

1. `face.py` menggeser titik wajah model supaya cocok dengan potret depan, lalu mengecat potret itu ke tekstur kulit. Koordinat titik wajah (`LANDMARKS`, `FACE`, `CROP`) khusus untuk sheet ini; gambar lain perlu titik baru.
2. `outfit.py` menggulung lengan, memasukkan kemeja, menambah ikat pinggang, dan mewarnai pakaian.
3. `hair.py` membuat helai rambut belah samping.
4. `anim.py` dan `clips.py` memindahkan rekaman gerak CMU ke rangka karakter.

```sh
pip install numpy scipy pillow trimesh embreex
mkdir src && cd src
git clone --depth 1 https://github.com/makehumancommunity/makehuman
git clone --depth 1 https://github.com/makehumancommunity/mpfb2
git clone --depth 1 https://github.com/una-dinosauria/cmu-mocap
git clone --depth 1 https://github.com/vidya-hub/makehuman-core   # cermin aset MakeHuman lengkap dengan teksturnya
cd ..
python build.py --src src --sheet model-sheet.jpeg --out ../../assets/character.glb
```

Gambar model sheet tidak disimpan di repo ini.
