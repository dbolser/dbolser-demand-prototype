import csv
import os

#Data_to_map

OUTPUT_CSV = './records/demand.csv'

USA_CONTRACTS_CSV = './data/usa_contracts_sam_gov.csv'
USA_CONTRACT_MAP = {
        'Title': 'title',
        'ResponseDeadLine':'closingDate',
        'Department/Ind.Agency':'funder',
        'Type':'stage',
        'Award$':'value',
        'Description':'description',
        'PrimaryContactFullname':'contact',
        'PrimaryContactEmail':'email',
        'PrimaryContactPhone':'phone',
        'Link':'link'
    }

CSV_LIST = [USA_CONTRACTS_CSV]
MAPPING_LIST = [USA_CONTRACT_MAP]

# Functions

def sample_data(file_path):
    """
    Helper function to inspect file
    """

    print(file_path)

    with open(file_path, 'r') as file:
        reader = csv.reader(file)
        headers = next(reader)
        rows = next(reader)
        rows = next(reader)
        rows = next(reader)
        rows = next(reader)
        
        for h,r in zip(headers,rows):
            print(h, ' : ',r )
            print()

    return

def get_valid_encoding(file_path):
    """
    Helper function to determine which encoding allows us to read the file.
    """
    encodings = ['utf-8', 'cp1252', 'latin1']
    
    for enc in encodings:
        try:
            with open(file_path, mode='r', encoding=enc) as f:

                f.read() 
            return enc
        except UnicodeDecodeError:
            continue
            
    return None

def map_and_append_csv_robust(input_file, output_file, column_mapping):
   
    detected_encoding = get_valid_encoding(input_file)
    
    if not detected_encoding:
        print("Error: Failed to decode file with utf-8, cp1252, or latin1.")
        return

    print(f"Reading {input_file} using {detected_encoding} encoding.")
    new_headers = list(column_mapping.values())
    
    try:
        file_exists = os.path.isfile(output_file)
        
        with open(input_file, mode='r', newline='', encoding=detected_encoding) as infile:
            reader = csv.DictReader(infile)
            
            with open(output_file, mode='a', newline='', encoding='utf-8') as outfile:
                writer = csv.DictWriter(outfile, fieldnames=new_headers)
                
                if not file_exists:
                    writer.writeheader()
                
                for row in reader:
                    mapped_row = {}
                    for old_col, new_col in column_mapping.items():
                        mapped_row[new_col] = row.get(old_col, "")
                    writer.writerow(mapped_row)
                    
        print(f"Successfully appended data to {output_file}")

    except Exception as e:
        print(f"An error occurred: {e}")


def process_all():

    for csvfile,mapping in zip (CSV_LIST,MAPPING_LIST):
    
        map_and_append_csv_robust(csvfile, OUTPUT_CSV, mapping)


    return


if __name__ == "__main__":


    #sample_data('./data/usa_contracts_sam_gov.csv')
    process_all()
    #sample_data('./records/demand.csv')


