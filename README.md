# Python Toolkit

Python 3.10+ uchun to‘rtta mustaqil terminal dasturi. Qo‘shimcha kutubxonalar kerak emas.
Terminalda shu papkaga o‘ting. Windows tizimida `python` o‘rniga `py` ham ishlaydi.

## Oylik xarajatlar
```sh
python toolkit.py expenses --add Transport 4500
python toolkit.py expenses --budget 500000
```
Xarajatlar so‘mda. Boshqa sanaga yozish yoki o‘sha oyni ko‘rish uchun `--day 2026-12-15` qo‘shing.

## CSV tahlilchisi
```sh
python toolkit.py csv sample.csv
```
`sample.csv` uchun misol

```csv
Mahsulot,Narx
Daftar,3000
Qalam,2000
Daftar,
```

UTF-8 faylning birinchi qatori ustun nomlaridan iborat bo‘lishi kerak.
Ajratgichni `--sep ";"` bilan o‘zgartirish mumkin. Har ustunda bo‘sh va noyob qiymatlar, sonlar uchun minimum, mediana va maksimum, matn uchun eng ko‘p uchragan uchta qiymat chiqadi.

## Lug‘at mashqi
```sh
python toolkit.py cards --add Buch kitob
python toolkit.py cards --limit 5
```
To‘g‘ri javobdan keyin takrorlash oralig‘i 1, 2, 4 kun tarzida 90 kungacha oshadi. Xato javob berilgan so‘z keyingi mashqda yana chiqadi.

## Vazifalar
```sh
python toolkit.py tasks --add "Python mashqi" --priority 3 --due 2027-01-10
python toolkit.py tasks --done 1
python toolkit.py tasks --all
```
Ustuvorlik 1 dan 3 gacha. 3 eng muhim. Tugatish uchun ro‘yxatda ko‘rsatilgan ID raqamini ishlating.

Shaxsiy ma’lumotlar joriy papkada toolkit.sqlite3 faylida saqlanadi. Ushbu bazani GitHub’ga yuklamang.
