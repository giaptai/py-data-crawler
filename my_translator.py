from concurrent.futures import ThreadPoolExecutor
from deep_translator import GoogleTranslator

def translate_property_parallel(text, target_langs, source_lang = 'ja'):
    def translate_to(lang):
        return lang, GoogleTranslator(source=source_lang, target=lang).translate(text)
    with ThreadPoolExecutor() as executor:
        results = dict(executor.map(translate_to, target_langs))
    
    return results


def parse_rent_simple(text):
    if text is None:
        return None

    text = text.strip()
    if "万" in text:
        number = float(text.replace("万円", "").replace("万", ""))
        return int(number * 10000)
    elif "円" in text:
        number = int(text.replace("円", "").replace(",", ""))
        return number
    else:
        return None
    
def parse_japanese_address_simple(address: str):
    prefecture = district = city = chome_banchi = None
    for mark in ["都", "道", "府", "県"]:
        if mark in address:
            idx = address.find(mark)
            prefecture = address[:idx+1]
            rest = address[idx+1:]
            break
    else:
        rest = address
    for mark in ["区", "市", "郡"]:
        if mark in rest:
            idx = rest.find(mark)
            district = rest[:idx+1]
            rest = rest[idx+1:]
            break
    if "丁目" in rest:
        idx = rest.find("丁目")
        city = rest[:idx]
        chome_banchi = rest[idx:]
    else:
        city = rest
        chome_banchi = None
    return prefecture, district, city, chome_banchi

def feture_checked_parse(feature_td):
    full_tx  = feature_td.get_text(strip=True)
    equip_tx_str = ""
    feature_tx_str = ""
    if "[設備]" in full_tx:
        parts = full_tx.split("[特徴]")
        equip_tx_str = parts[0].replace("[設備]", "").strip()
        if len(parts) > 1:
            feature_tx_str = parts[1].strip()
    equip_tx_str = equip_tx_str.replace("　", "") 
    feature_tx_str = feature_tx_str.replace("　", "")
    return equip_tx_str, feature_tx_str


