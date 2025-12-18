import csv
import os

def sample_data(file_path):

    print(file_path)

    with open(file_path, 'r') as file:
        reader = csv.reader(file)
        # next() grabs the first row (the header) and advances the iterator
        headers = next(reader)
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
                # Read the whole file (or a chunk) to force a decode error if one exists
                f.read() 
            return enc
        except UnicodeDecodeError:
            continue
            
    return None

def map_and_append_csv_robust(input_file, output_file, column_mapping):
    # 1. Determine the correct encoding
    detected_encoding = get_valid_encoding(input_file)
    
    if not detected_encoding:
        print("Error: Failed to decode file with utf-8, cp1252, or latin1.")
        return

    print(f"Reading {input_file} using {detected_encoding} encoding.")
    new_headers = list(column_mapping.values())
    
    try:
        file_exists = os.path.isfile(output_file)
        
        # Read with the detected encoding
        with open(input_file, mode='r', newline='', encoding=detected_encoding) as infile:
            reader = csv.DictReader(infile)
            
            # Write with standard utf-8 (best practice for new files)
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

    mapping = {
        'Title': 'title',
        'Link': 'link'
    }
    
    map_and_append_csv_robust('./data/usa_contracts_sam_gov.csv', './records/demand.csv', mapping)



    return


if __name__ == "__main__":


    sample_data('./data/usa_contracts_sam_gov.csv')


