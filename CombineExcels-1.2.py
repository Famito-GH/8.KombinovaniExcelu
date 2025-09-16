import os
import sys
import csv
import pandas as pd

def detect_header(file_path, delimiter=';'):
    with open(file_path, 'r', encoding='cp1252', errors='ignore') as f:
        sample = f.read(2048)
        try:
            return csv.Sniffer().has_header(sample)
        except csv.Error:
            return True

def combine_csv_files(directory_path, output_file, headers_exist, delimiter=';', decimal=','):
    csv_files = [f for f in os.listdir(directory_path) if f.lower().endswith('.csv')]
    total = len(csv_files)
    combined_df = pd.DataFrame()

    for idx, filename in enumerate(csv_files, start=1):
        file_path = os.path.join(directory_path, filename)
        percent = idx/total*100
        print(f"Processing file: {file_path} ({idx}/{total}, {percent:.1f}% complete)")

        header_arg = 0 if headers_exist else None
        df = pd.read_csv(
            file_path,
            encoding='cp1252',
            delimiter=delimiter,
            header=header_arg,
            decimal=decimal,
            engine='python'
        )
        combined_df = pd.concat([combined_df, df], ignore_index=True)

    print(f"\nWriting combined CSV to: {output_file}")
    combined_df.to_csv(
        output_file,
        index=False,
        sep=delimiter,
        decimal=decimal,
        header=headers_exist
    )
    print("Combined data written successfully.")

def main():
    # 1) Určení base_dir
    if getattr(sys, 'frozen', False):
        base_dir = os.path.dirname(sys.executable)
    else:
        base_dir = os.path.abspath(os.path.dirname(__file__))

    # 2) Seznam všech podadresářů v base_dir
    subdirs = [
        d for d in os.listdir(base_dir)
        if os.path.isdir(os.path.join(base_dir, d))
    ]

    # 3) Z nich vybereme ty, které obsahují alespoň jedno .csv
    csv_subdirs = []
    for d in subdirs:
        path = os.path.join(base_dir, d)
        if any(f.lower().endswith('.csv') for f in os.listdir(path)):
            csv_subdirs.append(d)

    # 4) Rozhodování
    if len(csv_subdirs) == 1:
        # Přesně jedna složka, zvolíme ji automaticky
        directory = os.path.join(base_dir, csv_subdirs[0])
        print(f"Automatically selected folder: {directory}")
    elif len(csv_subdirs) > 1:
        # Více možností, necháme uživatele vybrat
        print("Nalezeny tyto složky s CSV soubory:")
        for i, d in enumerate(csv_subdirs, start=1):
            print(f"  {i}) {d}")
        print(f"  {len(csv_subdirs)+1}) Zadat vlastní cestu")

        while True:
            choice = input("Vaše volba (číslo): ").strip()
            if not choice.isdigit():
                continue
            idx = int(choice)
            if 1 <= idx <= len(csv_subdirs):
                directory = os.path.join(base_dir, csv_subdirs[idx-1])
                break
            elif idx == len(csv_subdirs)+1:
                directory = input("Zadejte absolutní cestu k složce: ").strip()
                break
    else:
        # Žádná podložka s CSV, vyžádáme si ručně
        directory = input("Nebyla nalezena žádná složka s CSV. Zadejte absolutní cestu: ").strip()

    # 5) Ověříme, že složka existuje
    directory = os.path.abspath(directory)
    if not os.path.isdir(directory):
        print(f"Chyba: '{directory}' není platná složka.")
        sys.exit(1)

    # 6) Najdeme první CSV pro detekci hlavičky
    sample = [f for f in os.listdir(directory) if f.lower().endswith('.csv')]
    if not sample:
        print(f"Ve složce '{directory}' nejsou žádné CSV soubory.")
        sys.exit(1)
    headers_exist = detect_header(os.path.join(directory, sample[0]))

    # 7) Výstupní soubor vedle skriptu/exe
    output_file = os.path.join(base_dir, 'combined_file.csv')

    # 8) Spojení CSV
    combine_csv_files(directory, output_file, headers_exist)

if __name__ == '__main__':
    main()
