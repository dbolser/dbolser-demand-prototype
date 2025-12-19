import csv
import os
import json
import uuid
from multidict import MultiDict


from util import extract_plain_text,link_from_id

#Data_to_map
OUTPUT_CSV = './records/demand.csv'
 
# SAM_GOV

USA_CONTRACTS_CSV = './data/usa_contracts_sam_gov.csv'
USA_CONTRACT_MAP = MultiDict([
        ('','uuid'),
        ('Title', 'title'),
        ('ResponseDeadLine','closingDate'),
        ('Department/Ind.Agency','funder'),
        ('Type','stage'),
        ('Award$','value'),
        ('Description','description'),
        ('PrimaryContactFullname','contact'),
        ('PrimaryContactEmail','email'),
        ('PrimaryContactPhone','phone'),
        ('Link','link')
])

USA_CONTRACTS_FUNCTION_MAP = {}

# GRANTS_GOV

USA_GRANTS = './data/usa_grants_grants_gov_open.csv'

USA_GRANTS_MAP = MultiDict([
        ('','uuid'),
        ('opportunity_title', 'title'),
        ('close_date','closingDate'),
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
    'link':link_from_id
}

# SBIR_AWARDS_ALL

SBIR_AWARDS_ALL_CSV = 'data/usa_sbir_awards.csv'

USA_SBIR_AWARDS_MAP = MultiDict([
        ('','uuid'),
        ('Award Title', 'title'),
        ('Contract End Date','closingDate'),
        ('Agency','funder'),
        ('Phase','stage'),
        ('Award Amount','value'),
        ('Abstract','description'),
        ('PI Name','contact'),
        ('PI Email','email'),
        ('PI Phone','phone'),
        ('Company Website','link')
])

USA_SBIR_FUNCTION_MAP = {}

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


if __name__ == "__main__":

   
    process(1)

    #sample_data(USA_GRANTS)




#EOF