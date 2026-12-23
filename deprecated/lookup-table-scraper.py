## we want to only get "feature_id", "name", and "names"

# run using:
# cd main/static/main/feature-lookup-tables

# python ../../../../deprecated/lookup-table-scraper.py mapbox-boundaries-adm2-v3_2.json mapbox-boundaries-leg2-v3_2.json mapbox-boundaries-leg3-v3_2.json mapbox-boundaries-leg4-v3_2.json mapbox-boundaries-pos4-v3_2.json

import argparse
import json

def scrape(filename, identifier):
    with open(filename) as input_file:
        features_by_id = json.load(input_file)[identifier]["data"]["all"]

    ## extract "feature_id", "name", "names" parameters
    selected_features_by_id = {}
    for feature_data in features_by_id.values():
        if identifier == "pos4":
            selected_data = {"zipcode": feature_data["unit_code"]}
        else:
            selected_data = {"name": feature_data["name"], "state_code": feature_data["unit_code"][:2]}
        selected_features_by_id[feature_data["feature_id"]] = selected_data

    return selected_features_by_id


def main():
    parser = argparse.ArgumentParser(description='Read in the name of the json file(s)')
    parser.add_argument('filename', metavar='N', type=str, nargs='+',
                    help='name of the json file(s) of interest')
    arguments = parser.parse_args()

    ## write data to outfile
    outfile = "feature-lookup-tables.js"
    with open(outfile, "w") as outfile:
        for filename in arguments.filename:
            identifier = filename.split("-")[2] ## get identifier (ex. adm2, leg2, etc.)
            outfile.write("const " + identifier.upper() + " =\n")
            data = scrape(filename, identifier)
            json.dump(data, outfile)
            outfile.write("\n")

if __name__ == "__main__":
    main()