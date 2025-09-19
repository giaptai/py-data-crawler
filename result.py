import argparse 
import requests
import json

from datetime import datetime
from bs4 import BeautifulSoup

from my_enum import OUTPUT_KEYS
from my_enum  import DIRECTION_MAP
from my_enum  import FACILITY_MAP
from my_enum  import TARGET_LANGS

from my_translator import translate_property_parallel
from my_translator import parse_rent_simple
from my_translator import parse_japanese_address_simple
from my_translator import feture_checked_parse


parser = argparse.ArgumentParser(description="Crawler")
parser.add_argument("--url", required=True)
args = parser.parse_args()

data = {k: None for k in OUTPUT_KEYS}
data["create_date"] = datetime.now().isoformat()
data["link"] = args.url

res = requests.get(args.url)
res.encoding = res.apparent_encoding
soup = BeautifulSoup(res.text, "html.parser")

dd_tags = soup.find(class_="rent_view_side_info").find_all("dd")
dd_list = [dd.get_text(strip=True) for dd in dd_tags]

data["building_name_ja"] = dd_list[0]
data["building_type"] = dd_list[1]
data["structure"] = dd_list[2]
pref, dist, city, chome = parse_japanese_address_simple(dd_list[3])
data["prefecture"]= pref
data["city"] = city
data["district"] = dist
data["chome_banchi"] = chome
data["year"] = dd_list[5]

item_detail = soup.find(id="item_detail")
item_tables = item_detail.find_all(class_="item_table")
item_table_td = item_tables[0].find_all("td")

# NGT item table
item_table_td_tx = [ tx.get_text(strip=True) for tx in item_table_td]
data["unit_no"] = item_table_td_tx[0]
data["floor_no"] = item_table_td_tx[1]
data["room_type"] = item_table_td_tx[2]
data["size"] =  item_table_td_tx[4]

for jp_dir, key in DIRECTION_MAP.items():
    data[key] = "Y" if jp_dir in item_table_td_tx[6] else "N"
data["monthly_rent"] = item_table_td_tx[7]
if data["monthly_rent"]:
    data["numeric_guarantor"] = 0.5 * parse_rent_simple(item_table_td_tx[7])
    data["numeric_guarantor_max"] = 1.0 * parse_rent_simple(item_table_td_tx[7])
    data["numeric_agency"] = 1.1 * parse_rent_simple(item_table_td_tx[7])
    data["months_agency"] = 1.1
data["monthly_maintenance"] = item_table_td_tx[8]

deposit_gurantor = item_table_td_tx[9].split("/")
data["months_deposit"] = deposit_gurantor[0]
data["months_guarantor"] = deposit_gurantor[1] if deposit_gurantor[1].strip() != "-" else 0
keymoney_amortization = item_table_td_tx[10].split("/")
data["months_key"] = keymoney_amortization[0]
data["months_deposit_amortization"] = keymoney_amortization[1] if keymoney_amortization[1] != " -" else 0

# NGT item_table_alter
item_table_alter = item_detail.find(class_="item_table alter")
item_table_alter_td = item_table_alter.find_all("td")
item_table_alter_tx = [tx.get_text(strip=True) for tx in item_table_alter_td]
data["pets"] = "N" if item_table_alter_tx[0] == "-" else "Y"

# NGT feature checkbox
feature_td = item_tables[2].find_all("td")[10]
equip_tx_str, feature_tx_str = feture_checked_parse(feature_td)
for key in FACILITY_MAP.values():
    data[key] = "N"
for jp, key in FACILITY_MAP.items():
    if jp in equip_tx_str or jp in feature_tx_str:
        data[key] = "Y"

# NGT Unit discirption
unit_discirption_dt = item_tables[2].find_all("td")[12]
unit_discirption_tx = unit_discirption_dt.get_text()

data["property_description_ja"] = unit_discirption_tx

text_to_translate = f"{dd_list[0]}\n{unit_discirption_tx}"
translations = translate_property_parallel(
    text=text_to_translate,
    target_langs=TARGET_LANGS,
    source_lang="ja"
)

for lang in TARGET_LANGS:
    lines = translations[lang].split("\n")
    if len(lines) >= 2:
        if lang == "en":
            data["building_name_en"] = lines[0]
            data["property_description_en"] = lines[1]
        elif lang == "zh-CN":
            data["building_name_zh_CN"] = lines[0]
            data["property_description_zh_CN"] = lines[1]
        elif lang == "zh-TW":
            data["building_name_zh_TW"] = lines[0]
            data["property_description_zh_TW"] = lines[1]

print(json.dumps(data, indent=3, ensure_ascii=False))