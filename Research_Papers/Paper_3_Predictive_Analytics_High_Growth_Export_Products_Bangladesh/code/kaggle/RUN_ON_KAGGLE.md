# Running Paper 3 on Kaggle (manual route, because the local CLI is blocked)

## One-time: create the private dataset
1. Open https://www.kaggle.com/datasets and choose **New Dataset**.
2. Easiest: drag the single file `data/upload_package/epb_country_wise_export_raw.zip` (225 MB, 229 spreadsheets, screenshot excluded, names verified intact) into the upload box. Kaggle unpacks zip files automatically. (Alternative: drag the contents of `data/raw_data`; 421 MB.)
3. Title: `epb-country-wise-export-bd`. Set visibility to **Private**. Create.
4. Note the dataset URL; the notebooks find the files automatically under `/kaggle/input`.

## Notebook 01: inventory and layout profile
1. Open https://www.kaggle.com/code, choose **New Notebook**, then **File > Import Notebook** and upload `nb01_inventory_and_profile.ipynb` from this folder.
2. In the right panel choose **Add Input** and add the private dataset. Keep the notebook private.
3. Run all cells (Save Version > Save & Run All is also fine).
4. Download `manifest.csv`, `sheets.csv` and `profile_report.md` from the notebook output into `data/interim/` of this project (or paste `profile_report.md` into the chat).

The next step (parser and the four HS-level tables) is written from what that profile shows, because the older `.xls` layouts have not been inspected yet.
