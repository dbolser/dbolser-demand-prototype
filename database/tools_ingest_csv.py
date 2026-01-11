import csv
import os
import json
import uuid
from multidict import MultiDict


from util import extract_plain_text,link_from_id,standardize_date,clean_currency

#Data_to_map
OUTPUT_CSV = './records/demand.csv'
DATA_DIR = './data/'
TEST_DIR = './testdata/'

# SAM_GOV

USA_CONTRACTS_CSV = './data/usa_contracts_sam_gov.csv'
USA_CONTRACT_MAP = MultiDict([
        ('','uuid'),
        ('Title', 'title'),
        ('ResponseDeadLine','closingdate'),
        ('Department/Ind.Agency','funder'),
        ('Type','stage'),
        ('Award$','value'),
        ('Description','description'),
        ('PrimaryContactFullname','contact'),
        ('PrimaryContactEmail','email'),
        ('PrimaryContactPhone','phone'),
        ('Link','link')
])

USA_CONTRACTS_FUNCTION_MAP = {
    'closingdate':standardize_date,
    'value':clean_currency
}

# GRANTS_GOV

USA_GRANTS = './data/usa_grants_grants_gov_open.csv'

USA_GRANTS_MAP = MultiDict([
        ('','uuid'),
        ('opportunity_title', 'title'),
        ('close_date','closingdate'),
        ('agency_name','funder'),
        ('opportunity_status','stage'),
        ('award_ceiling','value'),
        ('summary_description','description'),
        ('agency_contact_description','contact'),
       ('agency_email_address','email'),
        ('agency_contact_description','phone'),
        ('opportunity_id','link')
])

USA_GRANTS_FUNCION_MAP = {
    'description':extract_plain_text,
    'link':link_from_id,
    'closingdate':standardize_date,
     'value':clean_currency
}

# SBIR_AWARDS_ALL

SBIR_AWARDS_ALL_CSV = 'data/usa_sbir_awards.csv'

USA_SBIR_AWARDS_MAP = MultiDict([
        ('','uuid'),
        ('Award Title', 'title'),
        ('Contract End Date','closingdate'),
        ('Agency','funder'),
        ('Phase','stage'),
        ('Award Amount','value'),
        ('Abstract','description'),
        ('PI Name','contact'),
        ('PI Email','email'),
        ('PI Phone','phone'),
        ('Company Website','link')
])

USA_SBIR_FUNCTION_MAP = {
    'closingdate':standardize_date,
     'value':clean_currency
}

# Create datasets to map

CSV_LIST = [USA_CONTRACTS_CSV,
            USA_GRANTS,
            SBIR_AWARDS_ALL_CSV]
MAPPING_LIST = [USA_CONTRACT_MAP,
                USA_GRANTS_MAP,
                USA_SBIR_AWARDS_MAP]
FUNCTION_LIST = [USA_CONTRACTS_FUNCTION_MAP,
                 USA_GRANTS_FUNCION_MAP,
                 USA_SBIR_FUNCTION_MAP]

TEST_CVLIST = ['./testdata/test_usa_contracts_sam_gov.csv',
                './testdata/test_usa_grants_grants_gov.csv',
                './testdata/test_usa_sbir_awards.csv']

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

        for h,r in zip(headers,rows):
            print(h, ' : ',r )
            print()

    return

def process_single_csv(source_path, dest_path, n_rows):
    """
    Copies the first N rows from one specific CSV to a destination path.
    """

    detected_encoding = get_valid_encoding(source_path)

    try:
        with open(source_path, mode='r', newline='', encoding=detected_encoding) as infile:
            reader = csv.reader(infile)
            with open(dest_path, mode='w', newline='', encoding='utf-8') as outfile:
                writer = csv.writer(outfile)
                
                for i, row in enumerate(reader):
                    if i >= n_rows:
                        break
                    writer.writerow(row)
        return True
    except Exception as e:
        print(f"Error processing {source_path}: {e}")
        return False

def process_folder_of_csvs(input_folder, output_folder, n_rows):
    """
    Iterates through a folder and uses process_single_csv for each file.
    """
    # Ensure the output directory exists
    if not os.path.exists(output_folder):
        os.makedirs(output_folder)
        print(f"Created folder: {output_folder}")

    # listdir returns only filenames; we combine them with folder paths
    files = [f for f in os.listdir(input_folder) if f.endswith('.csv')]
    
    if not files:
        print("No CSV files found in the input folder.")
        return

    for filename in files:
        source = os.path.join(input_folder, filename)
        destination = os.path.join(output_folder, f"test_{filename}")
        
        success = process_single_csv(source, destination, n_rows)
        if success:
            print(f"Done: {filename} -> test_{filename}")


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

def map_and_append_csv_robust(input_file, 
                              output_file, 
                              column_mapping,
                              function_map):
   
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


                        if new_col == 'uuid':
                            mapped_row[new_col] = str(uuid.uuid4())

                        elif new_col in list(function_map.keys()):
                            mapped_row[new_col] = function_map[new_col](row.get(old_col, ""))
                        else:
                            mapped_row[new_col] = row.get(old_col, "")

                    writer.writerow(mapped_row)
                    
        print(f"Successfully appended data to {output_file}")

    except Exception as e:
        print(f"An error occurred: {e}")

    return


def process_all():

    for csvfile,mapping,fmapping in zip (CSV_LIST,
                                         MAPPING_LIST,
                                         FUNCTION_LIST):
    
        map_and_append_csv_robust(csvfile, 
                                  OUTPUT_CSV, 
                                  mapping,
                                  fmapping)

    return

def process(dataset):

    map_and_append_csv_robust(CSV_LIST[dataset], 
                                OUTPUT_CSV, 
                                MAPPING_LIST[dataset],
                                FUNCTION_LIST[dataset])

    return

def process_all_test_data():

    
    for csvfile,mapping,fmapping in zip (TEST_CVLIST,
                                        MAPPING_LIST,
                                        FUNCTION_LIST):

        map_and_append_csv_robust(csvfile, 
                                    OUTPUT_CSV, 
                                    mapping,
                                    fmapping)


    return

if __name__ == "__main__":

   
    process(1)

    #sample_data(USA_GRANTS)

    #process_folder_of_csvs(DATA_DIR,TEST_DIR, 1000)

    #process_all_test_data()

    #process_all()

    pass


