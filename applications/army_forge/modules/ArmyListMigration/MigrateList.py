from ArmyBookUtils.Utils import book_name_to_json_name, add_unit_to_list

'''
Takes an army list and recreates it based on a different army book.
Optionally takes override list 
    (key:value where key is old keyword and value is new keyword to use in new list)
'''
def listToArmyBook(armyList, armyBook, bookName, overrides=None):
    army_book_json = book_name_to_json_name(bookName)
    new_army_list = {
        "Units": {}, 
        "ArmyBook": army_book_json, 
        "Price": 0, 
        "Revision": armyBook['Revision'], 
        "campaign_filter": False
    }
    for uuid in armyList["Units"].keys():
        unit = armyList["Units"][uuid]
        if overrides and unit["unit_type"] in overrides.keys():
            unittype = overrides[unit["unit_type"]]
        else:
            unittype = unit["unit_type"]
        #Add empty units to our new army list (no campaign XP, no upgrades)
        add_unit_to_list(new_army_list, armyBook, unittype, unitname=unit["name"], unit_uuid=uuid)
        #Look at each upgrade and see if they apply to the new Army List; if so, mark the upgrade as selected
        for upgrade in unit["upgrades"]:
            for choice in upgrade["choices"]:
                if choice["selected"]:
                    choicename = choice["name"]
                    if overrides and choicename in overrides.keys():
                        choicename = overrides[choicename]
                    for upgrade in new_army_list["Units"][uuid]["upgrades"]:
                        for choice in upgrade["choices"]:
                            if choice['name'] == choicename:
                                choice["selected"] = True
        #Copy Campaign XP and check each campaign upgrade to see if they apply to new army list

    return new_army_list
