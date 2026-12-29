import csv


def reshape_coordinates(
    input_file="all_countries_lat_long.csv", output_file="output.csv"
):
    """Group consecutive country coordinate triples into bounding-box rows for Ooni queries."""
    data = []
    with open(input_file, "r", encoding="utf-8") as file:
        csv_reader = csv.reader(file, delimiter=",")
        next(csv_reader, None)  # Skip header
        for row in csv_reader:
            country = row[0]
            lat = row[1]
            lng = row[2]
            data.append((country, lat, lng))

    output_data = []
    for i in range(0, len(data), 3):
        if i + 2 < len(data):
            country = data[i][0]
            lat1, lng1 = data[i][1], data[i][2]
            lat2, lng2 = data[i + 1][1], data[i + 1][2]
            lat3, lng3 = data[i + 2][1], data[i + 2][2]
            output_data.append((country, lat1, lng1, lat2, lng2, lat3, lng3))

    with open(output_file, "w", newline="", encoding="utf-8") as file:
        csv_writer = csv.writer(file, delimiter=",")
        csv_writer.writerow(
            ["Country", "lat", "long", "2nd_lat", "2nd_long", "3rd_lat", "3rd_long"]
        )
        csv_writer.writerows(output_data)

    print(f"Data has been written to {output_file}.")


if __name__ == "__main__":
    reshape_coordinates()
