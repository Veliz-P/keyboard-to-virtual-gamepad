from evdev import InputDevice, list_devices, ecodes
from typing import List
import time
class KeyboardPicker:
    def get_keyboards(self):
        found_keyboards : List[InputDevice] = []
        for path in list_devices():
            dev = InputDevice(path)
            caps = dev.capabilities()
            
            if ( ecodes.EV_KEY in caps 
                and ecodes.KEY_A in caps[ecodes.EV_KEY] ):
                found_keyboards.append(dev)
                
        return found_keyboards
    
    def check_keyboards(self, keyboards: List[InputDevice]):
        if len(keyboards) <= 1: 
            raise Exception('There should be at least two active keyboards running.')
        
    def pick_keyboard(self):
        kbds = self.get_keyboards()
        self.check_keyboards(kbds)
        selected_kb : InputDevice = None
        
        while True:
            print('Available keyboards: ')
            i = 0
            for kb in kbds:
                print(f"{i+1}. Device name: {kb.name}, Path: {kb.path}")
                i += 1
            user_input = input(f"Enter the keyboard number (1-{i}) or r to reload the list: ")
            
            if not user_input:
                print('Empty input, reloading selection...')
                continue
            if user_input == 'r':
                kbds = self.get_keyboards()
                self.check_keyboards(kbds)
                continue
            
            if not user_input.isdecimal():
                print('Invalid option, reloading selection...')
                continue
            
            numeric_option = int(user_input) 
            if numeric_option <= 0 or numeric_option > i:
                print('Invalid device number, reloading selection...') 
                continue
            selected_kb = kbds[numeric_option - 1]
            break
        
        while selected_kb.active_keys():
            print("Please release all keys on the selected keyboard before proceeding.")
            time.sleep(0.1)
        return selected_kb
            
    
    