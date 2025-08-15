# Late Data Parser for Wonderware Historian

This project provides a **Python parser** for late-arriving data stored in **Wonderware Historian** `.bin` files.  
Such files appear when devices or lower-level servers report values with **incorrect timestamps**. The parser helps you quickly see which tags contain delayed data, so you can take corrective actions.

---

## 📂 Repository Contents
- **`late_data_parser.py`** — parser script  
- **`example_bin_file/latedata.bin`** — example input file  
- **`file_structure.png`** — binary file structure diagram  
- **`out_example.png`** — sample parser output  

---

## ▶️ Usage

Run the parser with Python 3:

```bash
python late_data_parser.py
```

---

## 🧩 File Structure

![File Structure](file_structure.png)

Each file contains:
- **File header** — size, type, number of tags  
- **Tag info** — tag key/name, type (`Analog`, `Discrete`, `String`), value count  
- **Value records** — timestamp (FILETIME), quality, value  

---

## 📑 Example Output

![Example Output](out_example.png)

```
>>> time: 2017-12-08 06:08:04, quality: 192, Value: 2375.609
wwTagKey: 29618, tagType: 1, totalValues: 1
```

---

## 🚀 Features
- Parse **Analog (float32), Discrete (int), and String tags**  
- Convert **timestamps from FILETIME to UTC**  
- Display **quality and values** for each record  
- Identify tags with **shifted or invalid timestamps**  

---

## 📌 Repository Description

Parser for Wonderware Historian late data .bin files to inspect tags with incorrect timestamps.
