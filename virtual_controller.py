from evdev import UInput, ecodes, AbsInfo

AXIS = AbsInfo(
    value=0,
    min=-32768,
    max=32767,
    fuzz=0,
    flat=0,
    resolution=0,
)

HAT = AbsInfo(
    value=0,
    min=-1,
    max=1,
    fuzz=0,
    flat=0,
    resolution=0,
)

default_capabilities = {
    ecodes.EV_KEY: [
        ecodes.BTN_A,
        ecodes.BTN_B,
        ecodes.BTN_X,
        ecodes.BTN_Y,
        ecodes.BTN_TL, # L1
        ecodes.BTN_TR, # R1
        ecodes.BTN_TL2, # L2
        ecodes.BTN_TR2, # R2 
        ecodes.BTN_SELECT,
        ecodes.BTN_START,
        ecodes.BTN_MODE,
        ecodes.BTN_THUMBL,
        ecodes.BTN_THUMBR,
    ],
    ecodes.EV_ABS: [
        (ecodes.ABS_X, AXIS),
        (ecodes.ABS_Y, AXIS),
        (ecodes.ABS_RX, AXIS),
        (ecodes.ABS_RY, AXIS),
        (ecodes.ABS_HAT0X, HAT),
        (ecodes.ABS_HAT0Y, HAT),
    ],
}

DPAD_KEYS = {ecodes.KEY_LEFT, ecodes.KEY_RIGHT, ecodes.KEY_UP, ecodes.KEY_DOWN}
LEFT_STICK_KEYS = {ecodes.KEY_W, ecodes.KEY_A, ecodes.KEY_S, ecodes.KEY_D}
RIGHT_STICK_KEYS = {ecodes.KEY_T, ecodes.KEY_F, ecodes.KEY_G, ecodes.KEY_H}

class GamepadMapper:
    def __init__(self, name="Virtual Gamepad"):
        self.virtual_gamepad = UInput(
            default_capabilities,
            name=name,
            vendor=0x045E,
            product=0x028E,
            version=0x0110,
            bustype=0x03,
        )
        self.keys_pressed : set[int] = set()
    
    def update_left_stick(self):
        x = (
            (ecodes.KEY_D in self.keys_pressed)
            - (ecodes.KEY_A in self.keys_pressed)
        )
        y = (
            (ecodes.KEY_S in self.keys_pressed)
            - (ecodes.KEY_W in self.keys_pressed)
        )
        self.virtual_gamepad.write(ecodes.EV_ABS, ecodes.ABS_Y, y * AXIS.max)
        self.virtual_gamepad.write(ecodes.EV_ABS, ecodes.ABS_X, x * AXIS.max)
        self.virtual_gamepad.syn()
        
    def update_right_stick(self):
        x = (
            (ecodes.KEY_H in self.keys_pressed)
            - (ecodes.KEY_F in self.keys_pressed)
        )
        y = (
            (ecodes.KEY_G in self.keys_pressed)
            - (ecodes.KEY_T in self.keys_pressed)
        )
        self.virtual_gamepad.write(ecodes.EV_ABS, ecodes.ABS_RY, y * AXIS.max)
        self.virtual_gamepad.write(ecodes.EV_ABS, ecodes.ABS_RX, x * AXIS.max)
        self.virtual_gamepad.syn()
    
    def update_dpad(self):
        hat_x = (
            (ecodes.KEY_RIGHT in self.keys_pressed)
            - (ecodes.KEY_LEFT in self.keys_pressed)
        )
        hat_y = (
            (ecodes.KEY_DOWN in self.keys_pressed)
            - (ecodes.KEY_UP in self.keys_pressed)
        )
        self.virtual_gamepad.write(ecodes.EV_ABS, ecodes.ABS_HAT0X, hat_x)
        self.virtual_gamepad.write(ecodes.EV_ABS, ecodes.ABS_HAT0Y, hat_y)
        self.virtual_gamepad.syn()
    
    def map_key(self, code: int, value: int):
        #Dpad and Left Stick 
        if code in DPAD_KEYS | LEFT_STICK_KEYS | RIGHT_STICK_KEYS:
            if value == 1:
                self.keys_pressed.add(code)
            elif value == 0:
                self.keys_pressed.discard(code)
            else: 
                return
            
            if code in DPAD_KEYS:
                self.update_dpad()

            if code in LEFT_STICK_KEYS:
                self.update_left_stick()
                
            if code in RIGHT_STICK_KEYS:
                self.update_right_stick()
            return
        
        mapped_key_code : int
        match code:
            # Face Buttons
            case ecodes.KEY_J:
                mapped_key_code = ecodes.BTN_X
            case ecodes.KEY_K:
                mapped_key_code = ecodes.BTN_A
            case ecodes.KEY_L:
                mapped_key_code = ecodes.BTN_B
            case ecodes.KEY_I:
                mapped_key_code = ecodes.BTN_Y
            # Start / Select
            case ecodes.KEY_ENTER:
                mapped_key_code = ecodes.BTN_START
            case ecodes.KEY_SPACE:
                mapped_key_code = ecodes.BTN_SELECT
            # L1 / R1
            case ecodes.KEY_Q:
                mapped_key_code = ecodes.BTN_TL
            case ecodes.KEY_E:
                mapped_key_code = ecodes.BTN_TR
            # L2 / R2
            case ecodes.KEY_1:
                mapped_key_code = ecodes.BTN_TL2
            case ecodes.KEY_3:
                mapped_key_code = ecodes.BTN_TR2
            case _:
                return

        self.virtual_gamepad.write(ecodes.EV_KEY, mapped_key_code, value)
        self.virtual_gamepad.syn()