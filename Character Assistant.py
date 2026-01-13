"""
Character Assistant Gump Script for TazUO
Purpose: Creates a customizable Gump interface for character management with multiple panels.
Author: C0wb0y Crypt0 
"""

import API
import threading
import time
import os
import json

# Global variables for Gump management
THRESHOLD = 50
runic_atlas_serial = None
home_rune_button = None
eoo_target_graphic = None
last_follow_serial = None
eoo_last_target_serial = None  # To track the initial target for attack
current_gump = None
selector = 1  # Default to selector panel (small one)
current_auto_target_serial = None
button_map = []
current_x = 20
current_y = 20
enabled_flags = {}  # e.g., {'AutoConWeap': False, 'AutoEoO': False, 'RangedMode': False, 'AutoPrimary': False}
last_cast_time = 0  # Global timer for cast recovery (sec)
flag_event = threading.Event()  # Event to signal flag change to buff_manager
rebuild_sampire = False  # Flag to trigger rebuild in main thread
last_weapon_graphic = None  # To detect weapon swaps
engaged = False
current_pet_target_serial = None
mount_serial = None
leader_serial = None  # New global for leader to follow
shared_statue_serial = None
clock_statue_serial = None
shared_expiry = 0.0
clock_expiry = 0.0
TIMER_FILE = r"C:\TazUO\TazUO\LegionScripts\Igarashi\luck_timer.txt"
last_timer_update = 0
timer_rotate = 0
status_rotate = 0
last_status_update = 0

# Hardcoded map based on UO weapon graphics to primary ability mana costs
mana_cost_map = {
    0x0F4D: 30,  # Bardiche - Paralyzing Blow
    0x26BD: 30,  # Bladed Staff - Armor Ignore
    0x27A8: 30,  # Bokuto - Feint
    0x26BB: 30,  # Bone Harvester - Paralyzing Blow
    0x0F5E: 20,  # Broadsword - Crushing Blow
    0x13F6: 15,  # Butcher Knife - Infectious Strike
    0x0EC3: 30,  # Cleaver - Bleed Attack
    0x26C1: 30,  # Crescent Blade - Double Strike
    0x1441: 30,  # Cutlass - Bleed Attack
    0x27A9: 30,  # Daisho - Feint
    0x143E: 15,  # Halberd - Whirlwind Attack
    0x13FF: 30,  # Katana - Double Strike
    0x0F61: 30,  # Long Sword - Armor Ignore
    0x27A5: 20,  # No-Dachi - Crushing Blow
    0x0E3C: 30,  # Pickaxe - Double Strike
    0x2D33: 15,  # Radiant Scimitar - Whirlwind Attack
    0x26CE: 20,  # Rune Blade - Disarm
    0x0EC4: 30,  # Scimitar - Double Strike
    0x1400: 30,  # Scythe - Bleed Attack
    0x0EC2: 20,  # Skinning Knife - Shadow Strike
    0x13B9: 20,  # Viking Sword - Crushing Blow
    0x27ED: 20,  # Wakizashi - Frenzied Whirlwind
    0x0F49: 20,  # Axe - Crushing Blow
    0x0F47: 30,  # Battle Axe - Bleed Attack
    0x0F4B: 30,  # Double Axe - Double Strike
    0x0F45: 30,  # Executioner's Axe - Bleed Attack
    0x0F43: 30,  # Hatchet - Armor Ignore
    0x13FB: 15,  # Large Battle Axe - Whirlwind Attack
    0x1443: 30,  # Two Handed Axe - Double Strike
    0x13B0: 30,  # War Axe - Armor Ignore
    0x0DF0: 15,  # Black Staff - Whirlwind Attack
    0x13B4: 20,  # Club - Shadow Strike
    0x26BA: 20,  # Diamond Mace - Concussion Blow
    0x13F8: 20,  # Gnarled Staff - Concussion Blow
    0x143D: 30,  # Hammer Pick - Armor Ignore
    0x0F5C: 20,  # Mace - Concussion Blow
    0x143B: 30,  # Maul - Crushing Blow
    0x26BC: 20,  # Scepter - Crushing Blow
    0x0E81: 20,  # Shepherd's Crook - Crushing Blow
    0x1439: 15,  # War Hammer - Whirlwind Attack
    0x1407: 20,  # War Mace - Crushing Blow
    0x2D21: 15,  # Assassin Spike - Infectious Strike
    0x0F52: 20,  # Dagger - Shadow Strike
    0x26BF: 30,  # Double Bladed Staff - Double Strike
    0x1401: 30,  # Kryss - Armor Ignore
    0x27A7: 15,  # Lajatang - Defense Mastery
    0x26BE: 20,  # Lance - Dismount
    0x2D32: 30,  # Leafblade - Feint
    0x0E8D: 30,  # Pike - Paralyzing Blow
    0x1405: 30,  # War Fork - Bleed Attack
    0x13B2: 20,  # Bow - Paralyzing Blow
    0x0F50: 20,  # Crossbow - Concussion Blow
    0x13FD: 20,  # Heavy Crossbow - Dismount
    0x26C3: 30,  # Repeating Crossbow - Double Strike
    0x27AA: 30,  # Yumi - Armor Pierce
    # Add more as needed; default to 30 for unknown
}

secondary_mana_cost_map = {
    0x0F4D: 20,  # Bardiche - Dismount
    0x26BD: 20,  # Bladed Staff - Dismount
    0x27A8: 30,  # Bokuto - Nerve Strike
    0x26BB: 30,  # Bone Harvester - Mortal Strike
    0x0F5E: 30,  # Broadsword - Armor Ignore
    0x13F6: 20,  # Butcher Knife - Disarm
    0x0EC3: 15,  # Cleaver - Infectious Strike
    0x26C1: 30,  # Crescent Blade - Mortal Strike
    0x1441: 20,  # Cutlass - Shadow Strike
    0x27A9: 30,  # Daisho - Double Strike
    0x143E: 20,  # Halberd - Concussion Blow
    0x13FF: 30,  # Katana - Armor Ignore
    0x0F61: 20,  # Long Sword - Concussion Blow
    0x27A5: 25,  # No-Dachi - Riding Swipe
    0x0E3C: 20,  # Pickaxe - Disarm
    0x2D33: 15,  # Radiant Scimitar - Bladeweave
    0x26CE: 15,  # Rune Blade - Bladeweave
    0x0EC4: 30,  # Scimitar - Paralyzing Blow
    0x1400: 30,  # Scythe - Paralyzing Blow
    0x0EC2: 30,  # Skinning Knife - Bleed Attack
    0x13B9: 30,  # Viking Sword - Paralyzing Blow
    0x27ED: 30,  # Wakizashi - Double Strike
    0x0F49: 20,  # Axe - Dismount
    0x0F47: 20,  # Battle Axe - Concussion Blow
    0x0F4B: 15,  # Double Axe - Whirlwind Attack
    0x0F45: 30,  # Executioner's Axe - Mortal Strike
    0x0F43: 20,  # Hatchet - Disarm
    0x13FB: 30,  # Large Battle Axe - Bleed Attack
    0x1443: 20,  # Two Handed Axe - Shadow Strike
    0x13B0: 30,  # War Axe - Bleed Attack
    0x0DF0: 30,  # Black Staff - Paralyzing Blow
    0x13B4: 20,  # Club - Dismount
    0x26BA: 35,  # Diamond Mace - Force of Nature
    0x13F8: 35,  # Gnarled Staff - Force of Nature
    0x143D: 30,  # Hammer Pick - Mortal Strike
    0x0F5C: 20,  # Mace - Disarm
    0x143B: 30,  # Maul - Double Strike
    0x26BC: 30,  # Scepter - Mortal Strike
    0x0E81: 20,  # Shepherd's Crook - Disarm
    0x1439: 20,  # War Hammer - Crushing Blow
    0x1407: 30,  # War Mace - Mortal Strike
    0x2D21: 20,  # Assassin Spike - Shadow Strike
    0x0F52: 15,  # Dagger - Infectious Strike
    0x26BF: 15,  # Double Bladed Staff - Infectious Strike
    0x1401: 15,  # Kryss - Infectious Strike
    0x27A7: 20,  # Lajatang - Frenzied Whirlwind
    0x26BE: 20,  # Lance - Concussion Blow
    0x2D32: 30,  # Leafblade - Bleed Attack
    0x0E8D: 15,  # Pike - Infectious Strike
    0x1405: 20,  # War Fork - Disarm
    0x13B2: 30,  # Bow - Mortal Strike
    0x0F50: 30,  # Crossbow - Mortal Strike
    0x13FD: 20,  # Heavy Crossbow - Moving Shot
    0x26C3: 20,  # Repeating Crossbow - Moving Shot
    0x27AA: 30,  # Yumi - Double Shot
    # Add more as needed; default to 30 for unknown
}

# Helper function to get primary mana cost
def get_primary_mana_cost():
    weapon = API.FindLayer("OneHanded") or API.FindLayer("TwoHanded")
    if not weapon:
        return 30  # Default if no weapon
    weapon_graphic = weapon.Graphic
    return mana_cost_map.get(weapon_graphic, 30)  # Default 30 for unknown

# Helper function to get secondary mana cost
def get_secondary_mana_cost():
    weapon = API.FindLayer("OneHanded") or API.FindLayer("TwoHanded")
    if not weapon:
        return 30  # Default if no weapon
    weapon_graphic = weapon.Graphic
    return secondary_mana_cost_map.get(weapon_graphic, 30)  # Default 30 for unknown

# Luck timer functions
def load_luck_timers():
    global shared_statue_serial, clock_statue_serial, shared_expiry, clock_expiry
    if os.path.exists(TIMER_FILE):
        try:
            with open(TIMER_FILE, 'r') as f:
                data = json.load(f)
                shared_serial_str = data.get('shared_serial')
                clock_serial_str = data.get('clock_serial')
                shared_statue_serial = int(shared_serial_str) if shared_serial_str else None
                clock_statue_serial = int(clock_serial_str) if clock_serial_str else None
                shared_expiry = data.get('shared_expiry', 0.0)
                clock_expiry = data.get('clock_expiry', 0.0)
        except Exception as e:
            API.SysMsg(f"Failed to load luck timers: {str(e)}", 33)
            shared_expiry = 0.0
            clock_expiry = 0.0

def save_luck_timers():
    data = {
        'shared_serial': str(shared_statue_serial) if shared_statue_serial else None,
        'clock_serial': str(clock_statue_serial) if clock_statue_serial else None,
        'shared_expiry': shared_expiry,
        'clock_expiry': clock_expiry
    }
    try:
        with open(TIMER_FILE, 'w') as f:
            json.dump(data, f)
    except Exception as e:
        API.SysMsg(f"Failed to save luck timers: {str(e)}", 33)

def get_luck_timer_text():
    now = time.time()
    shared_remaining = shared_expiry - now
    clock_remaining = clock_expiry - now
    if shared_remaining > 0 and clock_remaining > 0:
        global timer_rotate
        if timer_rotate % 2 == 0:
            h = int(shared_remaining // 3600)
            m = int((shared_remaining % 3600) // 60)
            return f"Shared: {h}h {m}m"
        else:
            h = int(clock_remaining // 3600)
            m = int((clock_remaining % 3600) // 60)
            return f"Clock: {h}h {m}m"
    elif shared_remaining > 0:
        h = int(shared_remaining // 3600)
        m = int((shared_remaining % 3600) // 60)
        return f"Shared: {h}h {m}m"
    elif clock_remaining > 0:
        h = int(clock_remaining // 3600)
        m = int((clock_remaining % 3600) // 60)
        return f"Clock: {h}h {m}m"
    else:
        return "Ready"

def get_status_value():
    parts = []
    if enabled_flags.get('AutoConWeap', False):
        parts.append("C")
    if enabled_flags.get('AutoEoO', False):
        parts.append("(E)")
    if enabled_flags.get('AutoAttack', False):
        if enabled_flags.get('RangedMode', False):
            parts.append("R")
        else:
            parts.append("M")
    if enabled_flags.get('AutoPetAttack', False):
        if enabled_flags.get('Mount', False):
            parts.append("(TM)")
        else:
            parts.append("(T)")
    if enabled_flags.get('AutoPrimary', False):
        parts.append("1")
    if enabled_flags.get('AutoSecondary', False):
        parts.append("2")
    status_str = "".join(parts)
    if enabled_flags.get('FollowTarget', False) and leader_serial:
        follower = API.FindMobile(leader_serial)
        name = follower.Name if follower else "Unknown"
        if status_rotate % 2 == 0:
            return status_str if status_str else "Idle"
        else:
            return "*" + name + "*"
    else:
        return status_str if status_str else "Idle"

# Helper functions
def dispose_current_gump():
    global current_gump, current_x, current_y
    if current_gump:
        try:
            current_x = current_gump.GetX()
            current_y = current_gump.GetY()
        except AttributeError:
            pass
        try:
            current_gump.Dispose()
        except:
            pass
        current_gump = None

def get_hostiles(range_limit):
    mobiles = API.GetAllMobiles(None, range_limit, [API.Notoriety.Gray, API.Notoriety.Criminal, API.Notoriety.Murderer, API.Notoriety.Enemy])
    return [m for m in mobiles if m.Serial != API.Player.Serial and not API.IsFriend(m.Serial) and not m.IsDead]

def monitor_durability():
    # Updated list of equipment layers (based on TazUO API examples and standard UO layers)
    layers = [
        "OneHanded", "TwoHanded", "RightHand", "LeftHand", "Helmet", "Head",
        "Gloves", "Arms", "Shoes", "Legs", "Pants", "InnerLegs", "OuterLegs",
        "Chest", "Shirt", "InnerTorso", "MiddleTorso", "OuterTorso",
        "Cloak", "Neck", "Waist", "Finger1", "Finger2", "Bracelet1", "Bracelet2", "Earrings"
    ]

    while True:
        # Send the system message
        API.SysMsg("Actively Monitoring for Durability Below: " + str(THRESHOLD))

        # Check each layer
        for layer in layers:
            item = API.FindLayer(layer)
            if item:
                # Get item properties as string WITH wait=True to ensure props load
                props = API.ItemNameAndProps(item.Serial, True)
                if props:
                    # Find durability line
                    dur_line = next((l.strip() for l in props.split('\n') if l.strip().startswith("Durability")), None)
                    if dur_line:
                        # Remove "Durability" or "Durability:" and get the rest
                        dur_part = dur_line.replace("Durability", "", 1).replace(":", "", 1).strip()
                        # Now split on / and take first part
                        dur_str = dur_part.split('/')[0].strip()
                        try:
                            current_dur = int(dur_str)
                            if current_dur < THRESHOLD:
                                # Use item name, fallback to layer if empty
                                equip_name = item.Name if item.Name else layer
                                message = "'" + equip_name + "' has '" + str(current_dur) + "' durability remaining"
                                API.HeadMsg(message, API.Player.Serial)
                        except ValueError:
                            pass  # Skip if parsing fails

        # Wait 15 seconds
        API.Pause(15 * 1000)  # Use milliseconds for Pause

def toggle_script(name, rebuild_gump=True):
    global eoo_target_graphic, eoo_last_target_serial, current_auto_target_serial, mount_serial, engaged, leader_serial, shared_statue_serial, clock_statue_serial, shared_expiry, clock_expiry
    enabled_flags[name] = not enabled_flags.get(name, False)
    if name == 'AutoEoO':
        if enabled_flags[name]:  # Turning on
            API.SysMsg("Select target for Enemy of One", 946)
            selected_serial = API.RequestTarget(10.0)  # Direct serial return (UInt32 or None)
            if selected_serial is not None and selected_serial != 0:  # Valid selection check
                target_mobile = API.FindMobile(selected_serial)
                if target_mobile:
                    eoo_target_graphic = target_mobile.Graphic
                    eoo_last_target_serial = selected_serial
                    try:
                        API.Attack(selected_serial)
                        API.CastSpell('Enemy of One')
                        API.Pause(0.5)  # Short pause to ensure cast
                        API.Attack(selected_serial)  # Attack again to maintain target
                    except:
                        API.SysMsg("Failed to attack or cast EoO; disabling.", 33)
                        enabled_flags[name] = False
                        eoo_target_graphic = None
                        eoo_last_target_serial = None
                else:
                    enabled_flags[name] = False  # Invalid mobile, turn off
                    API.SysMsg("Invalid target selected; disabling EoO", 33)
            else:
                enabled_flags[name] = False  # No selection, timeout, or invalid serial; turn off
                API.SysMsg("No valid target selected; disabling EoO", 33)
            # Rebuild gump AFTER target selection to avoid canceling prompt
            if rebuild_gump:
                if selector == 2:
                    gui_sampire()
                elif selector == 4:
                    gui_misc()
        else:  # Turning off manually
            if eoo_target_graphic is not None:
                try:
                    API.CastSpell('Enemy of One')  # Cast to disable
                except:
                    API.SysMsg("Failed to cast EoO for disable.", 33)
                eoo_target_graphic = None
                eoo_last_target_serial = None
    elif name == 'AutoPrimary':
        if enabled_flags[name]:  # Turning on - disable secondary
            if enabled_flags.get('AutoSecondary', False):
                enabled_flags['AutoSecondary'] = False
                if API.SecondaryAbilityActive():
                    try:
                        API.ToggleAbility("secondary")
                    except:
                        API.SysMsg("Failed to deactivate Secondary Ability.", 33)
        else:  # Turning off
            if API.PrimaryAbilityActive():
                try:
                    API.ToggleAbility("primary")
                except:
                    API.SysMsg("Failed to deactivate Primary Ability.", 33)
    elif name == 'AutoSecondary':
        if enabled_flags[name]:  # Turning on - disable primary
            if enabled_flags.get('AutoPrimary', False):
                enabled_flags['AutoPrimary'] = False
                if API.PrimaryAbilityActive():
                    try:
                        API.ToggleAbility("primary")
                    except:
                        API.SysMsg("Failed to deactivate Primary Ability.", 33)
        else:  # Turning off
            if API.SecondaryAbilityActive():
                try:
                    API.ToggleAbility("secondary")
                except:
                    API.SysMsg("Failed to deactivate Secondary Ability.", 33)
    elif name == 'AutoAttack':
        if enabled_flags[name]:
            API.SetWarMode(True)
        else:
            API.SetWarMode(False)
            API.CancelAutoFollow()
            current_auto_target_serial = None
            global last_follow_serial
            last_follow_serial = None
    elif name == 'Mount':
        if enabled_flags[name]:
            # Dismount if currently mounted
            if API.FindLayer("Mount"):
                API.Dismount()
                API.Pause(0.8)
            API.SysMsg("Select your mount", 946)
            selected_serial = API.RequestTarget(10.0)
            if selected_serial is not None and selected_serial != 0:
                mount_mobile = API.FindMobile(selected_serial)
                if mount_mobile:
                    mount_serial = selected_serial
                    API.SysMsg("Mount selected.", 946)
                    # Remount
                    API.Mount(mount_serial)
                    API.Pause(0.8)
                else:
                    enabled_flags[name] = False
                    API.SysMsg("Invalid mount selected; disabling Mount.", 33)
            else:
                enabled_flags[name] = False
                API.SysMsg("No valid mount selected; disabling Mount.", 33)
        else:
            mount_serial = None
    elif name == 'AutoPetAttack':
        if not enabled_flags[name]:
            engaged = False
            current_pet_target_serial = None
    elif name == 'FollowTarget':
        if enabled_flags[name]:
            API.SysMsg("Select leader to follow", 946)
            selected_serial = API.RequestTarget(10.0)
            if selected_serial is not None and selected_serial != 0:
                target_mobile = API.FindMobile(selected_serial)
                if target_mobile:
                    leader_serial = selected_serial
                    API.AutoFollow(leader_serial)
                    API.SysMsg("Following leader.", 946)
                else:
                    enabled_flags[name] = False
                    API.SysMsg("Invalid leader selected; disabling Follow Leader.", 33)
            else:
                enabled_flags[name] = False
                API.SysMsg("No valid leader selected; disabling Follow Leader.", 33)
        else:
            API.CancelAutoFollow()
            leader_serial = None
            API.SysMsg("Stopped following leader.", 946)
    elif name in ['RepairBench', 'LuckBoost', 'JourneyHome']:
        if name == 'JourneyHome':
            if enabled_flags[name]:  # Only trigger when turning on
                if runic_atlas_serial is None or home_rune_button is None:
                    API.SysMsg("Runic Atlas or home rune not assigned.", 33)
                else:
                    try:
                        API.UseObject(runic_atlas_serial)
                        if not API.WaitForGump(498, 5.0):
                            raise Exception("Gump not appeared")
                        API.ReplyGump(home_rune_button, 498)
                        if not API.WaitForGump(498, 5.0):
                            raise Exception("Gump not appeared after rune select")
                        API.ReplyGump(5000, 498)
                        API.SysMsg("Journey Home initiated.", 946)
                    except:
                        API.SysMsg("Failed to journey home.", 33)
                enabled_flags[name] = False  # Reset flag immediately after action
                flag_event.set()
        elif name == 'LuckBoost':
            if enabled_flags[name]:  # Only trigger when turning on
                now = time.time()
                load_luck_timers()
                if shared_statue_serial is None:
                    API.SysMsg("Select a shared luck statue (10th Anniversary Sculpture, Lucky Abomination Skull, or Necrotic Brazier)", 946)
                    selected_serial = API.RequestTarget(10.0)
                    if selected_serial is not None and selected_serial != 0:
                        props = API.ItemNameAndProps(selected_serial, True).lower()
                        if "10th anniversary sculpture" in props or "lucky abomination skull" in props or "necrotic brazier" in props:
                            shared_statue_serial = selected_serial
                            API.SysMsg("Shared luck statue assigned.", 946)
                            save_luck_timers()
                        else:
                            API.SysMsg("Invalid shared luck statue.", 33)
                if shared_statue_serial and now >= shared_expiry:
                    try:
                        API.UseObject(shared_statue_serial)
                        API.Pause(0.5)
                        shared_expiry = now + 86400  # 24 hours
                        save_luck_timers()
                        API.SysMsg("Shared luck statue activated.", 946)
                    except:
                        API.SysMsg("Failed to activate shared luck statue.", 33)
                else:
                    if shared_statue_serial:
                        remaining = int((shared_expiry - now) / 3600)
                        API.SysMsg(f"Shared luck statue on cooldown for {remaining} hours.", 33)
                if clock_statue_serial is None:
                    API.SysMsg("Select Clock of Fortuitous Flame", 946)
                    selected_serial = API.RequestTarget(10.0)
                    if selected_serial is not None and selected_serial != 0:
                        props = API.ItemNameAndProps(selected_serial, True).lower()
                        if "clock of fortuitous flame" in props:
                            clock_statue_serial = selected_serial
                            API.SysMsg("Clock of Fortuitous Flame assigned.", 946)
                            save_luck_timers()
                        else:
                            API.SysMsg("Invalid clock statue.", 33)
                if clock_statue_serial and now >= clock_expiry:
                    try:
                        API.UseObject(clock_statue_serial)
                        API.Pause(0.5)
                        clock_expiry = now + 86400  # 24 hours
                        save_luck_timers()
                        API.SysMsg("Clock of Fortuitous Flame activated.", 946)
                    except:
                        API.SysMsg("Failed to activate Clock of Fortuitous Flame.", 33)
                else:
                    if clock_statue_serial:
                        remaining = int((clock_expiry - now) / 3600)
                        API.SysMsg(f"Clock of Fortuitous Flame on cooldown for {remaining} hours.", 33)
                enabled_flags[name] = False  # Reset flag immediately after action
                flag_event.set()
    flag_event.set()  # Signal the buff_manager to check flags immediately
    if rebuild_gump and name != 'AutoEoO':  # Avoid double rebuild for EoO since we handled it above
        # Force save position before rebuild
        if current_gump:
            try:
                current_x = current_gump.GetX()
                current_y = current_gump.GetY()
            except:
                pass
        if selector == 2:
            gui_sampire()
        elif selector == 4:
            gui_misc()

def get_checkbox_status(flag_name):
    return 0x2602 if enabled_flags.get(flag_name, False) else 0x2603

def get_color_status(flag_name):
    return 25 if enabled_flags.get(flag_name, False) else 9

def buff_manager():
    global last_cast_time, eoo_target_graphic, eoo_last_target_serial, rebuild_sampire
    last_eoo_time = 0  # Separate timer for EoO to avoid overlap with Consecrate
    priority_order = ['AutoConWeap', 'AutoEoO']  # Consecrate first
    while not API.Player.IsDead:
        flag_event.wait(timeout=1.0)
        if flag_event.is_set():
            flag_event.clear()
        for flag in priority_order:
            if not enabled_flags.get(flag, False):
                continue
            if flag == 'AutoConWeap':
                mobiles = API.GetAllMobiles(None, 12, [API.Notoriety.Gray, API.Notoriety.Criminal, API.Notoriety.Murderer, API.Notoriety.Enemy])
                arr = [m for m in mobiles if m.Serial != API.Player.Serial and not API.IsFriend(m.Serial) and not m.IsDead]
                range_limit = 10 if enabled_flags.get('RangedMode', False) else 2
                num_hostiles = len([m for m in arr if m.Distance <= range_limit])
                if num_hostiles > 0:
                    if last_cast_time == 0 or time.time() - last_cast_time >= 4:
                        try:
                            API.CastSpell('Consecrate Weapon')
                            last_cast_time = time.time()
                            chiv = API.GetSkill("Chivalry").Value
                            duration = 3 + (chiv / 15)
                            pause_time = duration * 0.8
                            start_pause = time.time()
                            end_time = start_pause + pause_time
                            while time.time() < end_time and enabled_flags.get(flag, False):
                                timeout = min(0.1, end_time - time.time())
                                flag_event.wait(timeout=timeout)
                                if flag_event.is_set():
                                    flag_event.clear()
                                    if not enabled_flags.get(flag, False):
                                        break
                        except:
                            API.SysMsg("Failed to cast Consecrate Weapon.", 33)
            elif flag == 'AutoEoO':
                if eoo_target_graphic is None:
                    continue  # No target set, skip
                mobiles = API.GetAllMobiles(None, 12, [API.Notoriety.Gray, API.Notoriety.Criminal, API.Notoriety.Murderer, API.Notoriety.Enemy])
                arr = [m for m in mobiles if m.Serial != API.Player.Serial and not API.IsFriend(m.Serial) and not m.IsDead and m.Graphic == eoo_target_graphic]
                num_same_type = len(arr)  # Count all within the 12-tile range
                if num_same_type == 0:
                    # No more hostiles of this type; disable EoO
                    try:
                        API.CastSpell('Enemy of One')  # Toggle off
                    except:
                        API.SysMsg("Failed to cast EoO for disable.", 33)
                    enabled_flags['AutoEoO'] = False
                    eoo_target_graphic = None
                    eoo_last_target_serial = None
                    flag_event.set()  # Signal change
                    if selector == 2:  # Set rebuild flag if in sampire panel
                        rebuild_sampire = True

def attack_manager():
    global last_weapon_graphic, rebuild_sampire, current_auto_target_serial, last_follow_serial
    while not API.Player.IsDead:
        primary_enabled = enabled_flags.get('AutoPrimary', False)
        secondary_enabled = enabled_flags.get('AutoSecondary', False)
        attack_enabled = enabled_flags.get('AutoAttack', False)
        ranged_mode = enabled_flags.get('RangedMode', False)
        any_ability = primary_enabled or secondary_enabled
        poll_interval = 1.0

        if any_ability or attack_enabled:
            # Weapon swap detection for abilities
            if any_ability:
                weapon = API.FindLayer("OneHanded") or API.FindLayer("TwoHanded")
                current_graphic = weapon.Graphic if weapon else None
                if current_graphic != last_weapon_graphic:
                    if primary_enabled:
                        enabled_flags['AutoPrimary'] = False
                        if API.PrimaryAbilityActive():
                            try:
                                API.ToggleAbility("primary")
                            except:
                                API.SysMsg("Failed to deactivate Primary Ability on weapon swap.", 33)
                    if secondary_enabled:
                        enabled_flags['AutoSecondary'] = False
                        if API.SecondaryAbilityActive():
                            try:
                                API.ToggleAbility("secondary")
                            except:
                                API.SysMsg("Failed to deactivate Secondary Ability on weapon swap.", 33)
                    last_weapon_graphic = current_graphic
                    if selector == 2:
                        rebuild_sampire = True
                    flag_event.set()
                    API.SysMsg("Weapon swap detected; disabling Auto Primary/Secondary.", 33)
                    API.Pause(0.5)
                    continue

            # Auto Attack logic (optimized to stick to one target, no jitter)
            if attack_enabled:
                scan_range = 10
                close_range = 10 if ranged_mode else 1
                hostiles = get_hostiles(scan_range)
                if not hostiles:
                    if last_follow_serial is not None:
                        API.CancelAutoFollow()
                        last_follow_serial = None
                    current_auto_target_serial = None
                else:
                    close_hostiles = [m for m in hostiles if m.Distance <= close_range]
                    target = None
                    if close_hostiles:
                        # Prefer current target if it's now in close range
                        if current_auto_target_serial:
                            current_list = [m for m in close_hostiles if m.Serial == current_auto_target_serial]
                            if current_list:
                                target = current_list[0]
                        # Else pick nearest close
                        if not target:
                            target = min(close_hostiles, key=lambda m: m.Distance)
                        # Attack close target (no follow needed)
                        API.Attack(target.Serial)
                        current_auto_target_serial = target.Serial
                        # Cancel any ongoing follow
                        if last_follow_serial is not None:
                            API.CancelAutoFollow()
                            last_follow_serial = None
                    else:
                        # No close hostiles: stick to current far target if valid, else pick nearest far
                        if current_auto_target_serial:
                            m = API.FindMobile(current_auto_target_serial)
                            if m and not m.IsDead and m.Distance <= scan_range and not API.IsFriend(m.Serial):
                                target = m
                            else:
                                current_auto_target_serial = None
                                last_follow_serial = None
                        if not target:
                            # Pick new nearest far target
                            nearest = min(hostiles, key=lambda m: m.Distance)
                            target = nearest
                            current_auto_target_serial = target.Serial
                        # Follow and attack far target (only if changed)
                        API.Attack(target.Serial)
                        if target.Serial != last_follow_serial:
                            if last_follow_serial is not None:
                                API.CancelAutoFollow()
                            API.AutoFollow(target.Serial)
                            last_follow_serial = target.Serial
                poll_interval = min(poll_interval, 0.2)

            # Primary ability logic
            if primary_enabled:
                mana_cost = get_primary_mana_cost()
                poll_p = 0.1 if API.Player.Mana >= mana_cost else 0.5
                poll_interval = min(poll_interval, poll_p)
                if not API.PrimaryAbilityActive() and API.Player.Mana >= mana_cost and not API.IsGlobalCooldownActive():
                    API.ToggleAbility("primary")

            # Secondary ability logic
            if secondary_enabled:
                mana_cost = get_secondary_mana_cost()
                poll_s = 0.1 if API.Player.Mana >= mana_cost else 0.5
                poll_interval = min(poll_interval, poll_s)
                if not API.SecondaryAbilityActive() and API.Player.Mana >= mana_cost and not API.IsGlobalCooldownActive():
                    API.ToggleAbility("secondary")

        API.Pause(poll_interval)

def pet_attack_manager():
    global engaged, current_pet_target_serial
    while not API.Player.IsDead:
        if not enabled_flags.get('AutoPetAttack', False):
            if engaged:
                if API.Player.InWarMode:
                    API.SetWarMode(False)
                    API.Pause(0.5)
                API.Msg("all follow me")
                API.Pause(0.5)
                engaged = False
                current_pet_target_serial = None
                API.SysMsg("Auto Pet Attack disabled, resetting state.", 946)
            API.Pause(1.0)
            continue
        pet_mountable = enabled_flags.get('Mount', False)
        search_range = 12
        monitor_range = 12
        if not engaged:
            # NOT ENGAGED: Scan for initial trigger
            if (pet_mountable and API.FindLayer("Mount")) or not pet_mountable:
                arr = get_hostiles(search_range)
                if arr:
                    arr.sort(key=lambda m: m.Distance)
                    closest_enemy = arr[0]
                    enemy_serial = closest_enemy.Serial
                    enemy_dist = closest_enemy.Distance
                    if enemy_dist <= monitor_range:
                        enemy_obj = API.FindMobile(enemy_serial)
                        if not enemy_obj or enemy_obj.IsDead:
                            API.Pause(0.5)
                            continue
                        API.SysMsg("Enemy detected at distance " + str(enemy_dist) + ", engaging.", 946)
                        # Dismount & INITIAL all kill
                        if pet_mountable:
                            API.Dismount()
                            API.SysMsg("Dismounted.", 946)
                            API.Pause(0.8)
                        max_retries = 3  # Limit to prevent infinite loops
                        retries = 0
                        command_issued = False
                        while retries < max_retries and not command_issued:
                            try:
                                API.Msg("all kill")
                                API.WaitForTarget()
                                API.Target(enemy_serial)
                                # Health monitoring for engagement verification
                                initial_hits = enemy_obj.Hits  # Record starting health
                                API.Pause(1.0)  # Adjusted to 1 second
                                enemy_obj = API.FindMobile(enemy_serial)  # Refresh object
                                if enemy_obj and enemy_obj.Hits == initial_hits:  # No change? Assume refusal
                                    API.SysMsg("No damage detected; retrying command.", 33)
                                    retries += 1
                                    API.Pause(0.5)  # Cooldown before retry
                                    continue
                                else:
                                    command_issued = True  # Engagement confirmed (health changed)
                            except Exception as e:
                                API.SysMsg(f"Error issuing command: {str(e)}", 33)
                                retries += 1
                                API.Pause(0.5)
                        if not command_issued:
                            API.SysMsg("Max retries reached; skipping engagement.", 33)
                            continue
                        API.SysMsg("Issued all kill on target.", 946)
                        API.Pause(0.5)
                        current_pet_target_serial = enemy_serial
                        engaged = True
            API.Pause(0.5)
        else:
            # ENGAGED: Monitor
            if pet_mountable:
                mount_obj = API.FindMobile(mount_serial)
                if not mount_obj or mount_obj.IsDead:
                    engaged = False
                    current_pet_target_serial = None
                    API.SysMsg("Mount invalid, resetting engagement.", 33)
                    API.Pause(0.5)
                    continue
            # Check if CURRENT target still exists/alive/within range
            current_target_obj = API.FindMobile(current_pet_target_serial)
            if current_target_obj and not current_target_obj.IsDead and current_target_obj.Distance <= monitor_range:
                # Current target alive and in range -> WAIT (pets fighting it)
                API.Pause(0.5)  # Adjusted to 0.5 seconds
                continue
            # Current target DEAD/GONE/FAR -> Check for new enemies
            arr = get_hostiles(monitor_range)
            if arr:
                # YES new enemies close -> Redeclare on closest
                arr.sort(key=lambda m: m.Distance)
                new_enemy_serial = arr[0].Serial
                new_enemy_obj = API.FindMobile(new_enemy_serial)
                if new_enemy_obj and not new_enemy_obj.IsDead:
                    API.SysMsg("Switching to new enemy.", 946)
                    max_retries = 3
                    retries = 0
                    command_issued = False
                    while retries < max_retries and not command_issued:
                        try:
                            API.Msg("all kill")
                            API.WaitForTarget()
                            API.Target(new_enemy_serial)
                            # Health monitoring for engagement verification
                            initial_hits = new_enemy_obj.Hits
                            API.Pause(1.0)  # Adjusted to 1 second
                            new_enemy_obj = API.FindMobile(new_enemy_serial)  # Refresh
                            if new_enemy_obj and new_enemy_obj.Hits == initial_hits:
                                API.SysMsg("No damage detected; retrying command.", 33)
                                retries += 1
                                API.Pause(0.5)
                                continue
                            else:
                                command_issued = True
                        except Exception as e:
                            API.SysMsg(f"Error issuing command: {str(e)}", 33)
                            retries += 1
                            API.Pause(0.5)
                    if not command_issued:
                        API.SysMsg("Max retries reached; skipping switch.", 33)
                        # Optionally force clear engagement here
                    else:
                        API.SysMsg("Issued all kill on new target.", 946)
                    API.Pause(0.5)
                    current_pet_target_serial = new_enemy_serial
                    continue  # Stay engaged
            # NO more enemies <=12 -> TRUE CLEAR
            API.SysMsg("No more enemies, clearing engagement.", 946)
            if API.Player.InWarMode:
                API.SetWarMode(False)
                API.Pause(0.5)
            API.Msg("all follow me")
            API.Pause(1.0)  # Longer pause for pets to respond
            # Follow loop until close enough to remount
            if pet_mountable and mount_serial:
                remount_tries = 0
                while remount_tries < 20 and not API.FindLayer("Mount"):  # Timeout ~10s
                    API.AutoFollow(mount_serial)
                    API.Pause(0.5)
                    mount_obj = API.FindMobile(mount_serial)
                    if mount_obj and mount_obj.Distance <= 1:
                        API.Mount(mount_serial)
                        API.SysMsg("Remounted.", 946)
                        API.Pause(0.8)
                        break
                    remount_tries += 1
                API.CancelAutoFollow()  # Clean up after remount
                if API.FindLayer("Mount"):
                    engaged = False  # Confirm reset
            else:
                engaged = False
                current_pet_target_serial = None
            API.Pause(0.5)
            
def follow_manager():
    global engaged, current_pet_target_serial, leader_serial, mount_serial
    was_close = True
    while not API.Player.IsDead:
        if not enabled_flags.get('FollowTarget', False):
            API.Pause(1.0)
            continue
        if leader_serial is None:
            API.Pause(1.0)
            continue
        leader_obj = API.FindMobile(leader_serial)
        if leader_obj is None:
            current_close = False
        else:
            if leader_obj.IsDead:
                API.SysMsg("Leader dead; disabling Follow Leader.", 33)
                enabled_flags['FollowTarget'] = False
                leader_serial = None
                API.CancelAutoFollow()
                API.Pause(1.0)
                continue
            distance = leader_obj.Distance
            current_close = (distance <= 8)
        if current_close:
            API.CancelAutoFollow()
            was_close = True
        else:
            pet_mountable = enabled_flags.get('Mount', False)
            if was_close:
                if engaged:
                    if API.Player.InWarMode:
                        API.SetWarMode(False)
                        API.Pause(0.5)
                    API.Msg("all follow me")
                    API.Pause(1.0)
                    if pet_mountable and mount_serial:
                        remount_tries = 0
                        while remount_tries < 20 and not API.FindLayer("Mount"):
                            API.AutoFollow(mount_serial)
                            API.Pause(0.5)
                            mount_obj = API.FindMobile(mount_serial)
                            if mount_obj and mount_obj.Distance <= 1:
                                API.Mount(mount_serial)
                                API.Pause(0.8)
                                break
                            remount_tries += 1
                        API.CancelAutoFollow()
                    engaged = False
                    current_pet_target_serial = None
                elif pet_mountable and not API.FindLayer("Mount"):
                    if API.Player.InWarMode:
                        API.SetWarMode(False)
                        API.Pause(0.5)
                    API.Msg("all follow me")
                    API.Pause(1.0)
                    if mount_serial:
                        remount_tries = 0
                        while remount_tries < 20 and not API.FindLayer("Mount"):
                            API.AutoFollow(mount_serial)
                            API.Pause(0.5)
                            mount_obj = API.FindMobile(mount_serial)
                            if mount_obj and mount_obj.Distance <= 1:
                                API.Mount(mount_serial)
                                API.Pause(0.8)
                                break
                            remount_tries += 1
                        API.CancelAutoFollow()
                was_close = False
            API.AutoFollow(leader_serial)
        API.Pause(0.25)  # Monitor every 0.25 seconds

# Approximate line with color box
def create_line(gump, x1, y1, x2, y2, color="#FFFFFF", thickness=2):
    line = API.Gumps.CreateGumpColorBox(1.0, color)
    line.SetX(int(x1))
    line.SetY(int(y1))
    line.SetWidth(int(x2 - x1))
    line.SetHeight(thickness)
    gump.Add(line)

# Calculate centered X for text
def calculate_centered_x(gui_width, text, average_char_width=6):
    text_width = len(text) * average_char_width
    return (gui_width - text_width) // 2

# Gump creation functions
def gui_selector():
    global current_gump, selector, button_map, current_x, current_y
    # Force save before dispose
    if current_gump:
        try:
            current_x = current_gump.GetX()
            current_y = current_gump.GetY()
        except:
            pass
    dispose_current_gump()
    selector = 1
    current_gump = API.Gumps.CreateGump(True, True, True)  # acceptMouseInput, canMove, keepOpen
    width, cell_size, height = 8, 35, 4
    gump_width = width * cell_size
    gump_height = height * cell_size
    current_gump.SetWidth(gump_width)
    current_gump.SetHeight(gump_height)
    # Simple background color box
    bg = API.Gumps.CreateGumpColorBox(0.8, "#2B2B2B")  # Dark gray background
    bg.SetWidth(gump_width)
    bg.SetHeight(gump_height)
    current_gump.Add(bg)

    button_map = []

    # Sampire Button
    sampire_btn = API.Gumps.CreateGumpButton("", normal=0x15AB, pressed=0x15AB, hover=0x15AB)
    sampire_btn.SetX(30)
    sampire_btn.SetY(45)
    sampire_btn.SetWidth(50)
    sampire_btn.SetHeight(45)
    current_gump.Add(sampire_btn)
    button_map.append(("sampire", sampire_btn))

    # Misc Button (shifted to center-ish)
    misc_btn = API.Gumps.CreateGumpButton("", normal=0x15CD, pressed=0x15CD, hover=0x15CD)
    misc_btn.SetX(200)
    misc_btn.SetY(45)
    misc_btn.SetWidth(50)
    misc_btn.SetHeight(45)
    current_gump.Add(misc_btn)
    button_map.append(("misc", misc_btn))

    # Title Text
    text = "Character Assistant"
    centered_x = calculate_centered_x(gump_width, text)
    title_label = API.Gumps.CreateGumpLabel(text, 946)
    title_label.SetX(centered_x)
    title_label.SetY(10)
    current_gump.Add(title_label)

    # Status Text (placeholder)
    status_label1 = API.Gumps.CreateGumpLabel("Status: ", 9)
    status_label1.SetX(25)
    status_label1.SetY(110)
    current_gump.Add(status_label1)

    status_label2 = API.Gumps.CreateGumpLabel(get_status_value(), 15)  # Dynamic value
    status_label2.SetX(75)
    status_label2.SetY(110)
    current_gump.Add(status_label2)

    # Event Menu Button (small)
    event_btn = API.Gumps.CreateGumpButton("", normal=0x2716, pressed=0x2716, hover=0x2716)
    event_btn.SetX(45)
    event_btn.SetY(14)
    event_btn.SetWidth(20)
    event_btn.SetHeight(20)
    current_gump.Add(event_btn)
    button_map.append(("event", event_btn))  # Placeholder action

    # Bot Menu Button (small)
    bot_btn = API.Gumps.CreateGumpButton("", normal=0x2716, pressed=0x2716, hover=0x2716)
    bot_btn.SetX(225)
    bot_btn.SetY(14)
    bot_btn.SetWidth(20)
    bot_btn.SetHeight(20)
    current_gump.Add(bot_btn)
    button_map.append(("bot", bot_btn))  # Placeholder action

    API.Gumps.AddGump(current_gump)
    current_gump.SetX(current_x)
    current_gump.SetY(current_y)
    # Force post-add get to verify
    try:
        post_x = current_gump.GetX()
        post_y = current_gump.GetY()
    except:
        pass

def gui_sampire():
    global current_gump, selector, button_map, current_x, current_y
    # Force save before dispose
    if current_gump:
        try:
            current_x = current_gump.GetX()
            current_y = current_gump.GetY()
        except:
            pass
    dispose_current_gump()
    selector = 2
    current_gump = API.Gumps.CreateGump(True, True, True)
    width, cell_size, height = 8, 35, 10  # Adjusted height for new row
    gump_width = width * cell_size
    gump_height = height * cell_size
    current_gump.SetWidth(gump_width)
    current_gump.SetHeight(gump_height)
    # Simple background color box
    bg = API.Gumps.CreateGumpColorBox(0.8, "#2B2B2B")  # Dark gray background
    bg.SetWidth(gump_width)
    bg.SetHeight(gump_height)
    current_gump.Add(bg)

    button_map = []

    # Top Buttons (Sampire active/collapsed)
    sampire_btn = API.Gumps.CreateGumpButton("", normal=0x15AB, pressed=0x15AB, hover=0x15AB)
    sampire_btn.SetX(30)
    sampire_btn.SetY(45)
    sampire_btn.SetWidth(50)
    sampire_btn.SetHeight(45)
    current_gump.Add(sampire_btn)
    button_map.append(("selector", sampire_btn))  # Collapse to selector

    misc_btn = API.Gumps.CreateGumpButton("", normal=0x15CD, pressed=0x15CD, hover=0x15CD)
    misc_btn.SetX(200)
    misc_btn.SetY(45)
    misc_btn.SetWidth(50)
    misc_btn.SetHeight(45)
    current_gump.Add(misc_btn)
    button_map.append(("misc", misc_btn))

    prompt = 120

    # Line 1
    create_line(current_gump, 54, prompt + 5, 234, prompt + 5)
    prompt += 10

    # Consecrate Weapon
    con_label = API.Gumps.CreateGumpLabel("Consecrate Weapon", get_color_status('AutoConWeap'))
    con_label.SetX(60)
    con_label.SetY(prompt + 5)
    current_gump.Add(con_label)

    con_checkbox = API.Gumps.CreateGumpButton("", normal=get_checkbox_status('AutoConWeap'), pressed=get_checkbox_status('AutoConWeap'), hover=get_checkbox_status('AutoConWeap'))
    con_checkbox.SetX(25)
    con_checkbox.SetY(prompt)
    con_checkbox.SetWidth(20)
    con_checkbox.SetHeight(20)
    current_gump.Add(con_checkbox)
    button_map.append(("con_weap", con_checkbox))

    prompt += 30

    # Enemy of One
    eoo_label = API.Gumps.CreateGumpLabel("Enemy of One", get_color_status('AutoEoO'))
    eoo_label.SetX(60)
    eoo_label.SetY(prompt + 5)
    current_gump.Add(eoo_label)

    eoo_btn = API.Gumps.CreateGumpButton("", normal=get_checkbox_status('AutoEoO'), pressed=get_checkbox_status('AutoEoO'), hover=get_checkbox_status('AutoEoO'))
    eoo_btn.SetX(25)
    eoo_btn.SetY(prompt)
    eoo_btn.SetWidth(20)
    eoo_btn.SetHeight(20)
    current_gump.Add(eoo_btn)
    button_map.append(("eoo", eoo_btn))

    prompt += 30

    # Auto Primary Attack
    primary_label = API.Gumps.CreateGumpLabel("Auto Primary Attack", get_color_status('AutoPrimary'))
    primary_label.SetX(60)
    primary_label.SetY(prompt + 5)
    current_gump.Add(primary_label)

    primary_btn = API.Gumps.CreateGumpButton("", normal=get_checkbox_status('AutoPrimary'), pressed=get_checkbox_status('AutoPrimary'), hover=get_checkbox_status('AutoPrimary'))
    primary_btn.SetX(25)
    primary_btn.SetY(prompt)
    primary_btn.SetWidth(20)
    primary_btn.SetHeight(20)
    current_gump.Add(primary_btn)
    button_map.append(("primary", primary_btn))

    prompt += 30

    # Auto Secondary Attack
    secondary_label = API.Gumps.CreateGumpLabel("Auto Secondary Attack", get_color_status('AutoSecondary'))
    secondary_label.SetX(60)
    secondary_label.SetY(prompt + 5)
    current_gump.Add(secondary_label)

    secondary_btn = API.Gumps.CreateGumpButton("", normal=get_checkbox_status('AutoSecondary'), pressed=get_checkbox_status('AutoSecondary'), hover=get_checkbox_status('AutoSecondary'))
    secondary_btn.SetX(25)
    secondary_btn.SetY(prompt)
    secondary_btn.SetWidth(20)
    secondary_btn.SetHeight(20)
    current_gump.Add(secondary_btn)
    button_map.append(("secondary", secondary_btn))

    prompt += 30

    # Line 2
    create_line(current_gump, 54, prompt + 5, 234, prompt + 5)
    prompt += 10

    # Auto Attack
    attack_label = API.Gumps.CreateGumpLabel("Auto Attack", get_color_status('AutoAttack'))
    attack_label.SetX(60)
    attack_label.SetY(prompt + 5)
    current_gump.Add(attack_label)

    attack_btn = API.Gumps.CreateGumpButton("", normal=get_checkbox_status('AutoAttack'), pressed=get_checkbox_status('AutoAttack'), hover=get_checkbox_status('AutoAttack'))
    attack_btn.SetX(25)
    attack_btn.SetY(prompt)
    attack_btn.SetWidth(20)
    attack_btn.SetHeight(20)
    current_gump.Add(attack_btn)
    button_map.append(("auto_attack", attack_btn))

    # Ranged (new, beside Auto Attack)
    ranged_label = API.Gumps.CreateGumpLabel("Ranged", get_color_status('RangedMode'))
    ranged_label.SetX(195)
    ranged_label.SetY(prompt + 5)
    current_gump.Add(ranged_label)

    ranged_btn = API.Gumps.CreateGumpButton("", normal=get_checkbox_status('RangedMode'), pressed=get_checkbox_status('RangedMode'), hover=get_checkbox_status('RangedMode'))
    ranged_btn.SetX(165)
    ranged_btn.SetY(prompt)
    ranged_btn.SetWidth(20)
    ranged_btn.SetHeight(20)
    current_gump.Add(ranged_btn)
    button_map.append(("ranged", ranged_btn))

    prompt += 30

    # Auto Pet Attack (below, left)
    pet_label = API.Gumps.CreateGumpLabel("Auto Pet Attack", get_color_status('AutoPetAttack'))
    pet_label.SetX(60)
    pet_label.SetY(prompt + 5)
    current_gump.Add(pet_label)

    pet_btn = API.Gumps.CreateGumpButton("", normal=get_checkbox_status('AutoPetAttack'), pressed=get_checkbox_status('AutoPetAttack'), hover=get_checkbox_status('AutoPetAttack'))
    pet_btn.SetX(25)
    pet_btn.SetY(prompt)
    pet_btn.SetWidth(20)
    pet_btn.SetHeight(20)
    current_gump.Add(pet_btn)
    button_map.append(("pet_attack", pet_btn))

    # Mount (below, right)
    mount_label = API.Gumps.CreateGumpLabel("Mount", get_color_status('Mount'))
    mount_label.SetX(195)
    mount_label.SetY(prompt + 5)
    current_gump.Add(mount_label)

    mount_btn = API.Gumps.CreateGumpButton("", normal=get_checkbox_status('Mount'), pressed=get_checkbox_status('Mount'), hover=get_checkbox_status('Mount'))
    mount_btn.SetX(165)
    mount_btn.SetY(prompt)
    mount_btn.SetWidth(20)
    mount_btn.SetHeight(20)
    current_gump.Add(mount_btn)
    button_map.append(("mount", mount_btn))

    # Status Text
    status_label1 = API.Gumps.CreateGumpLabel("Status: ", 9)
    status_label1.SetX(25)
    status_label1.SetY((height - 1) * cell_size)
    current_gump.Add(status_label1)

    status_label2 = API.Gumps.CreateGumpLabel(get_status_value(), 15)
    status_label2.SetX(75)
    status_label2.SetY((height - 1) * cell_size)
    current_gump.Add(status_label2)

    # Title
    text = "Character Assistant"
    centered_x = calculate_centered_x(gump_width, text)
    title_label = API.Gumps.CreateGumpLabel(text, 946)
    title_label.SetX(centered_x)
    title_label.SetY(10)
    current_gump.Add(title_label)

    # Event and Bot buttons
    event_btn = API.Gumps.CreateGumpButton("", normal=0x2716, pressed=0x2716, hover=0x2716)
    event_btn.SetX(45)
    event_btn.SetY(14)
    event_btn.SetWidth(20)
    event_btn.SetHeight(20)
    current_gump.Add(event_btn)
    button_map.append(("event", event_btn))

    bot_btn = API.Gumps.CreateGumpButton("", normal=0x2716, pressed=0x2716, hover=0x2716)
    bot_btn.SetX(225)
    bot_btn.SetY(14)
    bot_btn.SetWidth(20)
    bot_btn.SetHeight(20)
    current_gump.Add(bot_btn)
    button_map.append(("bot", bot_btn))

    API.Gumps.AddGump(current_gump)
    current_gump.SetX(current_x)
    current_gump.SetY(current_y)
    # Force post-add verify
    try:
        post_x = current_gump.GetX()
        post_y = current_gump.GetY()
    except:
        pass

def gui_misc():
    global current_gump, selector, button_map, current_x, current_y
    # Force save before dispose
    if current_gump:
        try:
            current_x = current_gump.GetX()
            current_y = current_gump.GetY()
        except:
            pass
    dispose_current_gump()
    selector = 4
    current_gump = API.Gumps.CreateGump(True, True, True)
    width, cell_size, height = 8, 35, 9  # Increased height for status row
    gump_width = width * cell_size
    gump_height = height * cell_size
    current_gump.SetWidth(gump_width)
    current_gump.SetHeight(gump_height)
    # Simple background
    bg = API.Gumps.CreateGumpColorBox(0.8, "#2B2B2B")
    bg.SetWidth(gump_width)
    bg.SetHeight(gump_height)
    current_gump.Add(bg)

    button_map = []

    # Top Buttons (Misc active/collapsed)
    sampire_btn = API.Gumps.CreateGumpButton("", normal=0x15AB, pressed=0x15AB, hover=0x15AB)
    sampire_btn.SetX(30)
    sampire_btn.SetY(45)
    sampire_btn.SetWidth(50)
    sampire_btn.SetHeight(45)
    current_gump.Add(sampire_btn)
    button_map.append(("sampire", sampire_btn))

    misc_btn = API.Gumps.CreateGumpButton("", normal=0x15CD, pressed=0x15CD, hover=0x15CD)
    misc_btn.SetX(200)
    misc_btn.SetY(45)
    misc_btn.SetWidth(50)
    misc_btn.SetHeight(45)
    current_gump.Add(misc_btn)
    button_map.append(("selector", misc_btn))  # Collapse to selector

    # Title
    text = "Character Assistant"
    centered_x = calculate_centered_x(gump_width, text)
    title_label = API.Gumps.CreateGumpLabel(text, 946)
    title_label.SetX(centered_x)
    title_label.SetY(10)
    current_gump.Add(title_label)

    prompt = 120

    # Top line
    create_line(current_gump, 54, prompt + 5, 234, prompt + 5)
    prompt += 10

    # Follow Leader
    leader_name = "---"
    if leader_serial:
        leader_mobile = API.FindMobile(leader_serial)
        if leader_mobile:
            leader_name = leader_mobile.Name
    follow_label = API.Gumps.CreateGumpLabel(f"Follow Leader: {leader_name}", get_color_status('FollowTarget'))
    follow_label.SetX(60)
    follow_label.SetY(prompt + 5)
    current_gump.Add(follow_label)

    follow_checkbox = API.Gumps.CreateGumpButton("", normal=get_checkbox_status('FollowTarget'), pressed=get_checkbox_status('FollowTarget'), hover=get_checkbox_status('FollowTarget'))
    follow_checkbox.SetX(25)
    follow_checkbox.SetY(prompt)
    follow_checkbox.SetWidth(20)
    follow_checkbox.SetHeight(20)
    current_gump.Add(follow_checkbox)
    button_map.append(("follow_target", follow_checkbox))

    prompt += 30

    # Repair Bench
    repair_label = API.Gumps.CreateGumpLabel("Repair Bench", get_color_status('RepairBench'))
    repair_label.SetX(60)
    repair_label.SetY(prompt + 5)
    current_gump.Add(repair_label)

    repair_checkbox = API.Gumps.CreateGumpButton("", normal=get_checkbox_status('RepairBench'), pressed=get_checkbox_status('RepairBench'), hover=get_checkbox_status('RepairBench'))
    repair_checkbox.SetX(25)
    repair_checkbox.SetY(prompt)
    repair_checkbox.SetWidth(20)
    repair_checkbox.SetHeight(20)
    current_gump.Add(repair_checkbox)
    button_map.append(("repair_bench", repair_checkbox))

    # Smith Hammer Icon (button for later)
    smith_icon = API.Gumps.CreateGumpButton("", normal=0x13E3, pressed=0x13E3, hover=0x13E3)
    smith_icon.SetX(200)
    smith_icon.SetY(prompt)
    smith_icon.SetWidth(20)
    smith_icon.SetHeight(20)
    current_gump.Add(smith_icon)
    button_map.append(("repair_icon", smith_icon))  # Placeholder action

    prompt += 30

    # Luck Boost
    luck_label = API.Gumps.CreateGumpLabel("Luck Boost", get_color_status('LuckBoost'))
    luck_label.SetX(60)
    luck_label.SetY(prompt + 5)
    current_gump.Add(luck_label)

    luck_checkbox = API.Gumps.CreateGumpButton("", normal=get_checkbox_status('LuckBoost'), pressed=get_checkbox_status('LuckBoost'), hover=get_checkbox_status('LuckBoost'))
    luck_checkbox.SetX(25)
    luck_checkbox.SetY(prompt)
    luck_checkbox.SetWidth(20)
    luck_checkbox.SetHeight(20)
    current_gump.Add(luck_checkbox)
    button_map.append(("luck_boost", luck_checkbox))

    # Timer Label
    timer_label = API.Gumps.CreateGumpLabel(get_luck_timer_text(), 946)
    timer_label.SetX(150)
    timer_label.SetY(prompt + 5)
    current_gump.Add(timer_label)

    # Potion of Glorious Fortune Image (static pic)
    potion_pic = API.Gumps.CreateGumpItemPic(0xA1E6, 25, 25) 
    potion_pic.SetX(130)
    potion_pic.SetY(prompt)
    current_gump.Add(potion_pic)

    # Overlay transparent clickable button for potion
    potion_btn = API.Gumps.CreateGumpButton("", normal=0, pressed=0, hover=0)
    potion_btn.SetX(130)
    potion_btn.SetY(prompt)
    potion_btn.SetWidth(25)
    potion_btn.SetHeight(25)
    potion_btn.SetAlpha(0)
    current_gump.Add(potion_btn)
    button_map.append(("potion_consume", potion_btn))

    prompt += 30

    # Journey Home
    journey_label = API.Gumps.CreateGumpLabel("Journey Home", get_color_status('JourneyHome'))
    journey_label.SetX(60)
    journey_label.SetY(prompt + 5)
    current_gump.Add(journey_label)

    journey_checkbox = API.Gumps.CreateGumpButton("", normal=get_checkbox_status('JourneyHome'), pressed=get_checkbox_status('JourneyHome'), hover=get_checkbox_status('JourneyHome'))
    journey_checkbox.SetX(25)
    journey_checkbox.SetY(prompt)
    journey_checkbox.SetWidth(20)
    journey_checkbox.SetHeight(20)
    current_gump.Add(journey_checkbox)
    button_map.append(("journey_home", journey_checkbox))

    # Runic Atlas Image (static pic)
    atlas_pic = API.Gumps.CreateGumpItemPic(0x9C16, 25, 25)
    atlas_pic.SetX(150)
    atlas_pic.SetY(prompt)
    current_gump.Add(atlas_pic)

    # Overlay transparent clickable button
    atlas_btn = API.Gumps.CreateGumpButton("", normal=0, pressed=0, hover=0)
    atlas_btn.SetX(150)
    atlas_btn.SetY(prompt)
    atlas_btn.SetWidth(25)
    atlas_btn.SetHeight(25)
    atlas_btn.SetAlpha(0)
    current_gump.Add(atlas_btn)
    button_map.append(("journey_icon", atlas_btn))

    prompt += 30

    # Bottom line
    create_line(current_gump, 54, prompt + 5, 234, prompt + 5)

    # Status Text (placeholder)
    status_label1 = API.Gumps.CreateGumpLabel("Status: ", 9)
    status_label1.SetX(25)
    status_label1.SetY((height - 1) * cell_size)
    current_gump.Add(status_label1)

    status_label2 = API.Gumps.CreateGumpLabel(get_status_value(), 15)  # Dynamic value
    status_label2.SetX(75)
    status_label2.SetY((height - 1) * cell_size)
    current_gump.Add(status_label2)

    # Event and Bot buttons (as in other panels)
    event_btn = API.Gumps.CreateGumpButton("", normal=0x2716, pressed=0x2716, hover=0x2716)
    event_btn.SetX(45)
    event_btn.SetY(14)
    event_btn.SetWidth(20)
    event_btn.SetHeight(20)
    current_gump.Add(event_btn)
    button_map.append(("event", event_btn))

    bot_btn = API.Gumps.CreateGumpButton("", normal=0x2716, pressed=0x2716, hover=0x2716)
    bot_btn.SetX(225)
    bot_btn.SetY(14)
    bot_btn.SetWidth(20)
    bot_btn.SetHeight(20)
    current_gump.Add(bot_btn)
    button_map.append(("bot", bot_btn))

    API.Gumps.AddGump(current_gump)
    current_gump.SetX(current_x)
    current_gump.SetY(current_y)
    # Force post-add verify
    try:
        post_x = current_gump.GetX()
        post_y = current_gump.GetY()
    except:
        pass
    
# Main click handling loop
def run_click_loop():
    global button_map, rebuild_sampire, last_timer_update, timer_rotate, last_status_update, status_rotate
    last_timer_update = time.time()
    timer_rotate = 0
    last_status_update = time.time()
    status_rotate = 0
    while True:
        # Process UI callbacks for button interactions
        API.ProcessCallbacks()
        
        # Save position if gump moved
        if current_gump:
            try:
                current_x = current_gump.GetX()
                current_y = current_gump.GetY()
            except AttributeError:
                pass
        
        # Check for button clicks
        for action, control in button_map:
            if control.HasBeenClicked():
                # Force save on click
                if current_gump:
                    try:
                        current_x = current_gump.GetX()
                        current_y = current_gump.GetY()
                    except:
                        pass
                if action == "sampire":
                    gui_sampire()
                elif action == "misc":
                    gui_misc()
                elif action == "selector":
                    gui_selector()
                elif action == "con_weap":
                    toggle_script('AutoConWeap')
                elif action == "eoo":
                    toggle_script('AutoEoO')
                elif action == "ranged":
                    toggle_script('RangedMode')
                elif action == "primary":
                    toggle_script('AutoPrimary')
                elif action == "secondary":
                    toggle_script('AutoSecondary')
                elif action == "auto_attack":
                    toggle_script('AutoAttack')
                elif action == "pet_attack":
                    toggle_script('AutoPetAttack')
                elif action == "mount":
                    toggle_script('Mount')
                elif action == "follow_target":
                    toggle_script('FollowTarget')
                elif action == "repair_bench":
                    toggle_script('RepairBench')
                elif action == "luck_boost":
                    toggle_script('LuckBoost')
                elif action == "journey_home":
                    toggle_script('JourneyHome')
                elif action == "potion_consume":
                    API.SysMsg("Target Potion of Glorious Fortune to consume", 946)
                    selected_serial = API.RequestTarget(10.0)
                    if selected_serial is not None and selected_serial != 0:
                        props = API.ItemNameAndProps(selected_serial, True).lower()
                        if "potion of glorious fortune" in props:
                            try:
                                API.UseObject(selected_serial)
                                API.SysMsg("Potion consumed.", 946)
                            except:
                                API.SysMsg("Failed to consume potion.", 33)
                        else:
                            API.SysMsg("Not a Potion of Glorious Fortune.", 33)
                # Icon buttons (placeholders; add functions later)
                elif action in ["repair_icon", "journey_icon"]:
                    if action == "journey_icon":
                        API.SysMsg("Select your Runic Atlas", 946)
                        selected_serial = API.RequestTarget(10.0)
                        if selected_serial is not None and selected_serial != 0:
                            item = API.FindItem(selected_serial)
                            if item and item.Graphic == 0x9C16:
                                global runic_atlas_serial
                                runic_atlas_serial = selected_serial
                                API.SysMsg("Runic Atlas assigned. Now assign home rune.", 946)
                                # Get page
                                API.ClearJournal()
                                API.SysMsg("Say the page number for the Home Rune (1-6)", 946)
                                page = None
                                start_time = time.time()
                                while time.time() - start_time < 30:
                                    entries = API.GetJournalEntries(30)
                                    if entries:
                                        line = entries[-1]  # Last entry
                                        input_str = line.Text.strip()
                                        try:
                                            page = int(input_str)
                                            if 1 <= page <= 6:
                                                break
                                            else:
                                                API.SysMsg("Invalid page, say again (1-6)", 33)
                                                API.ClearJournal()
                                        except ValueError:
                                            API.ClearJournal()
                                    API.Pause(0.2)
                                if page is None:
                                    API.SysMsg("Timeout for page input.", 33)
                                    break  # Or continue to next
                                # Get position
                                API.ClearJournal()
                                API.SysMsg(f"Say the rune position on page {page} (1-8)", 946)
                                position = None
                                start_time = time.time()
                                while time.time() - start_time < 30:
                                    entries = API.GetJournalEntries(30)
                                    if entries:
                                        line = entries[-1]
                                        input_str = line.Text.strip()
                                        try:
                                            position = int(input_str)
                                            if 1 <= position <= 8:
                                                break
                                            else:
                                                API.SysMsg("Invalid position, say again (1-8)", 33)
                                                API.ClearJournal()
                                        except ValueError:
                                            API.ClearJournal()
                                    API.Pause(0.2)
                                if position is None:
                                    API.SysMsg("Timeout for position input.", 33)
                                    break
                                # Calculate button
                                rune_index = (page - 1) * 8 + (position - 1)
                                global home_rune_button
                                home_rune_button = 50000 + rune_index
                                API.SysMsg(f"Home rune set.", 946)
                            else:
                                API.SysMsg("Invalid item selected.", 33)
                        else:
                            API.SysMsg("No item selected.", 33)
                    else:
                        API.SysMsg(f"Icon clicked: {action}", 946)
                # For other buttons, add actions; for now, sysmsg
                else:
                    API.SysMsg(f"Button clicked: {action}", 946)
                break  # Handle one click per iteration

        now = time.time()
        # Check for timer update
        if now - last_timer_update > 5 and selector == 4:
            timer_rotate += 1
            last_timer_update = now
            gui_misc()

        # Check for status rotation
        if now - last_status_update > 2:
            if enabled_flags.get('FollowTarget', False) and leader_serial:
                status_rotate += 1
                last_status_update = now
                if selector == 1:
                    gui_selector()
                elif selector == 2:
                    gui_sampire()
                elif selector == 4:
                    gui_misc()

        # Check for rebuild signal from buff_manager
        if rebuild_sampire:
            gui_sampire()
            rebuild_sampire = False
        
        API.Pause(0.1)

# Main function
def main():
    # Initial weapon check
    global last_weapon_graphic
    weapon = API.FindLayer("OneHanded") or API.FindLayer("TwoHanded")
    last_weapon_graphic = weapon.Graphic if weapon else None

    load_luck_timers()  # Load luck timers at start

    gui_selector()  # Start with selector Gump
    t_buff = threading.Thread(target=buff_manager, daemon=True)
    t_buff.start()
    t_attack = threading.Thread(target=attack_manager, daemon=True)
    t_attack.start()
    t_pet = threading.Thread(target=pet_attack_manager, daemon=True)
    t_pet.start()
    t_follow = threading.Thread(target=follow_manager, daemon=True)
    t_follow.start()
    t_monitor = threading.Thread(target=monitor_durability, daemon=True)
    t_monitor.start()
    run_click_loop()  # Run the main click loop

main()