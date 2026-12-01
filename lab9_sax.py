
import os
import xml.sax


class RestaurantHandler(xml.sax.ContentHandler):

    def __init__(self):
        super().__init__()
        self.restaurants = {}
        self.current_id = None
        self.current_tag = ""
        self.text_buffer = []

    def startElement(self, name, attrs):
        self.current_tag = name
        if name.lower() == "restaurant":
            self.current_id = attrs.get("ID") or attrs.get("id")
        self.text_buffer = []

    def characters(self, content):
        self.text_buffer.append(content)

    def endElement(self, name):
        if name.lower() == "name" and self.current_id:
            restaurant_name = "".join(self.text_buffer).strip()
            self.restaurants[self.current_id] = restaurant_name

        if name.lower() == "restaurant":
            self.current_id = None
        self.current_tag = ""


class SalesHandler(xml.sax.ContentHandler):

    def __init__(self, restaurants_map, limit=25):
        super().__init__()
        self.restaurants_map = restaurants_map
        self.limit = limit
        self.records = []

    def startElement(self, name, attrs):
        if len(self.records) >= self.limit:
            return

        if name.lower() == "sales":
            date_val = attrs.get("date", "")
            rest_id = attrs.get("ID") or attrs.get("id", "")
            rev_raw = attrs.get("revenue", "0")

            try:
                revenue_val = int(rev_raw)
            except ValueError:
                revenue_val = 0

            if revenue_val < 800:
                restaurant_name = self.restaurants_map.get(
                    rest_id, f"Unknown ({rest_id})"
                )
                self.records.append((revenue_val, date_val, restaurant_name))


def main():
    restaurants_file = "Restaurants.xml"
    sales_file = "Sales.xml"

    restaurant_handler = RestaurantHandler()
    xml.sax.parse(restaurants_file, restaurant_handler)
    restaurants = restaurant_handler.restaurants

    sales_handler = SalesHandler(restaurants, limit=25)
    xml.sax.parse(sales_file, sales_handler)

    header = f"{'Revenue':<12} | {'date':<14} | {'Restaurant Name'}"
    print(header)
    print("-" * len(header))

    for rev, dt, name in sales_handler.records:
        print(f"${rev:<11} | {dt:<14} | {name}")


if __name__ == "__main__":
    main()
