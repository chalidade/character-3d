# Pembuat kendaraan

Setiap kendaraan ditulis sebagai satu skrip yang menghasilkan satu file GLB, tanpa Blender.

```sh
pip install numpy scipy shapely pillow scikit-image trimesh embreex
python3 motor-matic.py ../../assets/motor-matic.glb
```

| Skrip | Hasil |
| --- | --- |
| `motor-matic.py` | skuter matic abu-abu |
| `motor-trail.py` | motor trail merah |
| `motor-bebek.py` | motor bebek tua, tiga varian: `standar`, `pedagang`, `harian` (tulis setelah nama berkas) |
| `motor-matic-ramping.py` | matic biru yang ramping, spion lipat, garis cyan |
| `motor-anti-banjir.py` | bebek trail oranye: dua snorkel, knalpot tinggi, crash bar, boks belakang |
| `motor-ojek-paket.py` | bebek hijau dengan tas kirim, sandaran penumpang, dan dudukan HP |
| `becak.py` | becak, kabin penumpang di depan ikut berbelok |
| `mobil-hatchback.py` | mobil hatchback kuning, lima pintu |
| `mobil-keluarga.py` | mobil keluarga merah, tujuh kursi |

`shape.py` berisi alat bentuk (garis tepi, panel, pipa, potongan), `wheels.py` ban dan rem, `car.py` bodi mobil, `paint.py` motif batik dan kayu.
Bentuk ditulis dalam piksel tampak samping: `u` dari depan ke belakang, `v` ke bawah, `w` ke samping. Hasilnya meter, menghadap +z, roda di y = 0.

## Bagian yang bergerak

| Node | Gerak | Kendaraan |
| --- | --- | --- |
| `WheelFront`, `WheelRear` | `rotation.x` | motor |
| `Steer` | `rotation.y`, sudut setang | motor |
| `Stand` | `rotation.x`, 0 terlipat, `extras.standAngle` turun | motor |
| `Steer` | `rotation.y`, seluruh kabin | becak |
| `WheelFrontL`, `WheelFrontR`, `WheelRear`, `Crank` | `rotation.x` | becak |
| `SteerL`, `SteerR` | `rotation.y` | mobil |
| `WheelFrontL/R`, `WheelRearL/R` | `rotation.x` | mobil |
| `DoorFL/FR/RL/RR` | `rotation.y` sampai `extras.openAngle` | mobil |
| `Tailgate` | `rotation.x` sampai `extras.openAngle` | mobil |
| `SteeringWheel` | `rotation.z` | mobil |

Node `Vehicle` menyimpan ukuran di `extras`: `kind`, `wheelRadius`, `wheelbase`, `seat`, `grips`, dan titik lain untuk menempatkan pengendara, semuanya dalam meter.

Tidak ada logo atau nama merek asli. Jangan ditambah tanpa izin pemiliknya.

`sound-horeg.py` punya node tambahan: `Trailer` (berputar di gandengan, `extras.length` jaraknya ke roda), `Head0..9` (lampu yang bergerak, `extras` `pan` dan `tilt`), `Jacks` (kaki penyangga, `extras.up`), dan `Cones` (corong speaker). Material dengan `extras.night` menyala saat `on`.
