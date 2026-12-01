from pathlib import Path
import pdfplumber
import pandas as pd

def extract_invoices_to_excel(pdf_folder: Path, output_excel: Path):
    records = []

    for pdf_path in sorted(pdf_folder.glob("*.pdf")):
        with pdfplumber.open(pdf_path) as pdf:
            text = "\n".join(page.extract_text() or "" for page in pdf.pages)

        row = {"Source_File": pdf_path.name}
        for line in text.splitlines():
            key, sep, val = line.partition(":")
            if not sep:
                continue
            val = val.strip()
            if key == "INVOICE":
                row["Invoice_ID"] = val
            elif key == "Date":
                row["Date"] = val
            elif key == "Client":
                row["Client"] = val
            elif key == "Service":
                row["Service"] = val
            elif key == "Total Amount":
                row["Total_USD"] = float(val.replace("$", ""))

        records.append(row)

    df = pd.DataFrame(records)
    df.to_excel(output_excel, index=False)
    print(f"Extracted {len(df)} invoices into {output_excel.name}!")

if __name__ == "__main__":
    base = Path(__file__).parent
    extract_invoices_to_excel(base / "sample_invoices", base / "extracted_invoices.xlsx")
