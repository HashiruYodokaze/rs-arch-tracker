import time
import sqlite3
from pathlib import Path

def get_table_list(table) -> list:
    results = conn.execute("SELECT name FROM " + table + " ORDER BY id").fetchall()
    data_list = []
    for res in results:
        data_list.append(res["name"])
    return data_list

def get_restore_mats(artefact) -> dict:
    mat_dict = {}
    results = conn.execute("SELECT material, quantity FROM list_art_mat WHERE artefact = ?", (artefact,)).fetchall()
    for res in results:
        mat_dict[res["material"]] = res["quantity"]
    return mat_dict

def prompt_artefacts():
    digsite_list = get_table_list("digsites")
    dig_choice = 0
    while not (1 <= dig_choice <= len(digsite_list)):
        print("Select a digsite:")
        for i, site in enumerate(digsite_list):
            print(f"    {i + 1}. {site}")
        dig_choice = input("Input digsite number: ")
        try:
            dig_choice = int(dig_choice)
        except:
            dig_choice = 0
    dig_choice -= 1

    results = conn.execute("SELECT name FROM hotspots WHERE digsite = ?", (digsite_list[dig_choice],)).fetchall()
    hotspot_list = []
    for res in results:
        hotspot_list.append(res["name"])
    hot_choice = 0
    while not (1 <= hot_choice <= len(hotspot_list)):
        print("Select a hotspot:")
        for i, spot in enumerate(hotspot_list):
            print(f"    {i + 1}. {spot}")
        hot_choice = input("Input hotspot number: ")
        try:
            hot_choice = int(hot_choice)
        except:
            hot_choice = 0
    hot_choice -= 1

    results = conn.execute("SELECT artefact FROM list_hot_art WHERE hotspot = ?", (hotspot_list[hot_choice],)).fetchall()
    artefact_list = []
    for res in results:
        artefact_list.append(res["artefact"])
    art_choice = 0
    while not (1 <= art_choice <= len(artefact_list)):
        print("Select an artefact:")
        for i, art in enumerate(artefact_list):
            print(f"    {i + 1}. {art}")
        art_choice = input("Input artefact number: ")
        try:
            art_choice = int(art_choice)
        except:
            art_choice = 0
    art_choice -= 1

    return artefact_list[art_choice]

def add_artefact_damaged(new_artefact):
    query = """
    UPDATE artefacts
    SET owned_damaged = owned_damaged + 1
    WHERE name = ?
    """
    conn.execute(query, (new_artefact,))
    conn.commit()
    results = conn.execute("SELECT name, owned_damaged FROM artefacts WHERE name = ?", (new_artefact,)).fetchall()
    for res in results:
        print(f"Damaged {res["name"]} artefacts now in possession: {res["owned_damaged"]}")
    time.sleep(2)

def update_materials():
    mat_list = []
    all_mats = get_table_list("materials")
    for material in all_mats:
        mat_amt = -1
        while not (0 <= mat_amt <= 2147483647):
            mat_amt = input(f"Amount of {material}: ")
            try:
                mat_amt = int(mat_amt)
            except:
                mat_amt = -1
        mat_list.append({"name": material, "owned": mat_amt})
    conn.executemany("UPDATE materials SET owned = :owned WHERE name = :name", mat_list)
    conn.commit()
    print("Materials updated!")
    time.sleep(2)

def update_artefact(artefact):
    print("-"*20)
    damaged = input(f"Number of DAMAGED {artefact} artefact(s) owned (default 0): ")
    try: 
        damaged = int(damaged)
    except:
        damaged = 0
    restored = input(f"Number of RESTORED {artefact} artefact(s) owned (default 0): ")
    try: 
        restored = int(restored)
    except:
        restored = 0
    conn.execute("UPDATE artefacts SET owned_damaged = ?, owned_restored = ? WHERE name = ?", (damaged, restored, artefact))
    conn.commit()


def update_all_artefacts():
    artefact_list = get_table_list("artefacts")
    for artefact in artefact_list:
        update_artefact(artefact)
    print("-"*50)
    print("All artefacts updated!")
    time.sleep(2)

def submit_artefacts():
    collector_list = get_table_list("collectors")
    collr_choice = 0
    while not (1 <= collr_choice <= len(collector_list)):
        print("Select a collector:")
        for i, colr in enumerate(collector_list):
            print(f"    {i + 1}. {colr}")
        collr_choice = input("Input collector number: ")
        try:
            collr_choice = int(collr_choice)
        except:
            collr_choice = 0
    collr_choice -= 1
    chosen_collr = collector_list[collr_choice]

    collector_loop = True
    while collector_loop:

        print("-"*50)

        results = conn.execute("SELECT name, completed FROM collections WHERE collector = ?", (chosen_collr,)).fetchall()
        collection_list = []
        for res in results:
            collection_list.append({
                "coll_name": res["name"],
                "coll_comp": True if res["completed"] == 1 else False})
        coll_choice = 0
        while not (1 <= coll_choice <= len(collection_list)):
            print("Select a collection:")
            for i, coll in enumerate(collection_list):
                comp_status = ""
                if coll["coll_comp"]:
                    comp_status = " (completed)"
                print(f"    {i + 1}. {coll["coll_name"]}{comp_status}")
            coll_choice = input("Input collection number: ")
            try:
                coll_choice = int(coll_choice)
            except:
                coll_choice = 0
        coll_choice -= 1
        chosen_coll = collection_list[coll_choice]["coll_name"]

        print("-"*50)

        query = """
        SELECT a.name, lca.submitted, a.owned_restored
        FROM artefacts a
        JOIN list_coll_art lca ON a.name = lca.artefact
        JOIN collections c ON c.name = lca.collection
        WHERE c.name = ?
        """
        results = conn.execute(query, (chosen_coll,)).fetchall()
        artefact_list = {
            "submitted": [],
            "unsubmitted": [],
            "unowned": []
        }
        for res in results:
            if res["submitted"] == 1:
                artefact_list["submitted"].append(res["name"])
            elif res["owned_restored"] > 0:
                artefact_list["unsubmitted"].append({"name": res["name"], "owned": res["owned_restored"]})
            else:
                artefact_list["unowned"].append(res["name"])

        if len(artefact_list["submitted"]) > 0:
            print("Submitted artefacts:")
            for sub_art in artefact_list["submitted"]:
                print(f"    {sub_art}")
            print("")

        if len(artefact_list["unowned"]) > 0:
            print("Unrestored/unowned artefacts:")
            for uno_art in artefact_list["unowned"]:
                print(f"    {uno_art}")
            print("")

        if len(artefact_list["unsubmitted"]) == 0:
            print("No restored artefacts available to submit!")
            time.sleep(2)
            break

        art_choice = 0
        while not (1 <= art_choice <= len(artefact_list)):
            print("Select a restored artefact to submit:")
            for i, art in enumerate(artefact_list["unsubmitted"]):
                print(f"    {i + 1}. {art["name"]} (owned: {art["owned"]})")
            art_choice = input("Input artefact number: ")
            try:
                art_choice = int(art_choice)
            except:
                art_choice = 0
        art_choice -= 1

        print("-"*50)

        chosen_art = artefact_list['unsubmitted'][art_choice]["name"]
        print(f"Submitting artefact: \"{chosen_art}\" to collection: \"{chosen_coll}\"...")

        conn.execute("UPDATE artefacts SET owned_restored = owned_restored - 1 WHERE name = ?", (chosen_art,))
        conn.execute("UPDATE list_coll_art SET submitted = 1 WHERE collection = ? AND artefact = ?", (chosen_coll, chosen_art))
        conn.commit()

        time.sleep(2)

        print("-"*50)

        if check_complete_collection(chosen_coll):
            print("Final artefact submitted! Marking collection as completed...")
            conn.execute("UPDATE collections SET completed = 1 WHERE name = ?", (chosen_coll,))
            conn.execute("UPDATE list_coll_art SET submitted = 0 WHERE collection = ?", (chosen_coll,))
            conn.commit()
            print("-"*50)

        print(f"Submit more artefacts to {chosen_collr}?")
        keep_going = input("(Y / [N]): ")

        if keep_going.lower() in ["yes", "y"]:
            continue
        else:
            collector_loop = False

    time.sleep(2)

def check_complete_collection(collection):
    result = conn.execute("SELECT COUNT(submitted) - SUM(submitted) FROM list_coll_art WHERE collection = ?", (collection,)).fetchone()
    return result[0] == 0

def report_mats_for_all_artefacts():
    total_mats = {x: 0 for x in get_table_list("materials")}

    results = conn.execute("SELECT name, owned_damaged FROM artefacts WHERE owned_damaged > 0")
    artefacts_to_restore = {}
    for res in results:
        artefacts_to_restore[res["name"]] = res["owned_damaged"]

    print("All damaged artefacts to repair:")

    for art, art_qty in artefacts_to_restore.items():
        print(f"    {art_qty}x {art}")
        needed_mats = get_restore_mats(art) # mat, qty
        for mat, mat_qty in needed_mats.items():
            total_mats[mat] += (mat_qty * art_qty)

    print("\nTotal materials needed:")
    for mat, mat_qty in total_mats.items():
        if mat_qty != 0:
            print(f"    {mat_qty}x {mat}")

def restore_artefacts():
    
    pass

def main():

    choice = 0

    while choice not in [1, 2, 3, 4, 5, 6, 99]:
        print("="*50)
        print("Select a function:")
        print("    1. Add new damaged artefact")
        print("    2. Update material storage")
        print("    3. Restore artefacts - WIP")
        print("    4. Submit artefacts")
        print("    5. Bulk-update owned artefacts")
        print("    6. Needed materials to restore all damaged artefacts")
        print("    99. Quit")

        choice = input("Input function number: ")
        try:
            choice = int(choice)
        except:
            choice = 0

    match choice:
        case 1:
            print("="*50)
            valid_artefacts = get_table_list("artefacts")
            new_artefact = None
            while new_artefact not in valid_artefacts:
                if new_artefact == "LIST":
                    new_artefact = prompt_artefacts()
                else:
                    if isinstance(new_artefact, str):
                        print("Invalid artefact - check spelling/capitalization, include apostrophes and hyphens!")
                    print("Type artifact name, or LIST for prompted list")
                    new_artefact = input("New artefact name: ")
            add_artefact_damaged(new_artefact)

        case 2:
            print("="*50)
            print("input amount of each material owned")
            print("Recommend using 'Information' > 'Material storage' option on arch journal")
            update_materials()

        case 3:
            print("="*50)
            restore_artefacts()
        case 4:
            print("="*50)
            submit_artefacts()
        case 5:
            print("="*50)
            print("Input mode:")
            print("    1. Update single artefact")
            print("    2. Update all artefacts")
            print("    9. Back to function menu")

            mode = 0
            while mode not in [1, 2, 9]:
                mode = input("Select mode: ")
                try:
                    mode = int(mode)
                except:
                    mode = 0

            match mode:

                case 1:
                    valid_artefacts = get_table_list("artefacts")
                    updatable_artefact = None
                    while updatable_artefact not in valid_artefacts:
                        if updatable_artefact == "LIST":
                            updatable_artefact = prompt_artefacts()
                        else:
                            if isinstance(updatable_artefact, str):
                                print("Invalid artefact - check spelling/capitalization, include apostrophes and hyphens!")
                            print("Type artifact name, or LIST for prompted list")
                            updatable_artefact = input("New artefact name: ")
                    update_artefact(updatable_artefact)

                case 2:
                    update_all_artefacts()

                case 9:
                    pass





        case 6:
            print("="*50)
            report_mats_for_all_artefacts()
        case 99:
            print("="*50)
            exit()


if __name__ == "__main__":

    db_path = Path("./rs_arch.db")

    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row

    if not db_path.exists():
        print("Database not found!")
        exit()

    while True:
        main()
