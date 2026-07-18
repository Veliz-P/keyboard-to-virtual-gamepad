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
        self.keys_pressed: set[int] = set()
        self.hat_x : int = 0
        self.hat_y : int = 0
    
    def update_left_stick_x(self):
        AXIS_MAX = 32767
        x = 0
        if ecodes.KEY_D in self.keys_pressed:
            x = 1
        elif ecodes.KEY_A in self.keys_pressed:
            x = -1
        self.virtual_gamepad.write(ecodes.EV_ABS, ecodes.ABS_X, x * AXIS_MAX)
    
    def update_left_stick_y(self):
        AXIS_MAX = 32767
        y = 0
        if ecodes.KEY_S in self.keys_pressed:
            y = 1
        elif ecodes.KEY_W in self.keys_pressed:
            y = -1
        self.virtual_gamepad.write(ecodes.EV_ABS, ecodes.ABS_Y, y * AXIS_MAX)
    
    def update_left_stick(self):
        self.update_left_stick_x()
        self.update_left_stick_y()
        self.virtual_gamepad.syn()
    
    def update_dpad(self):
        self.virtual_gamepad.write(
            ecodes.EV_ABS,
            ecodes.ABS_HAT0X,
            self.hat_x
        )
        self.virtual_gamepad.write(
            ecodes.EV_ABS,
            ecodes.ABS_HAT0Y,
            self.hat_y
        )
        self.virtual_gamepad.syn()
    
    def map_key(self, code: int, value: int):
        # DPad
        if code in (ecodes.KEY_LEFT, ecodes.KEY_RIGHT, ecodes.KEY_UP, ecodes.KEY_DOWN):
            match code:
                case ecodes.KEY_LEFT:
                    self.hat_x  = -1 if value else 0
                case ecodes.KEY_RIGHT:
                    self.hat_x = 1 if value else 0
                case ecodes.KEY_UP: 
                    self.hat_y = -1 if value else 0
                case ecodes.KEY_DOWN:
                    self.hat_y = 1 if value else 0 
            self.update_dpad()
            return
        # Left Stick
        if code in (ecodes.KEY_W, ecodes.KEY_A, ecodes.KEY_S, ecodes.KEY_D):
            if value == 1:
                self.keys_pressed.add(code)
            elif value == 0:
                self.keys_pressed.discard(code)
            else:
                return
            self.update_left_stick()
            return
        
        match code:
            # Face Buttons
            case ecodes.KEY_J:
                self.virtual_gamepad.write(ecodes.EV_KEY, ecodes.BTN_X, value)
            case ecodes.KEY_K:
                self.virtual_gamepad.write(ecodes.EV_KEY, ecodes.BTN_A, value)
            case ecodes.KEY_L:
                self.virtual_gamepad.write(ecodes.EV_KEY, ecodes.BTN_B, value)
            case ecodes.KEY_I:
                self.virtual_gamepad.write(ecodes.EV_KEY, ecodes.BTN_Y, value)
            # Start / Select
            case ecodes.KEY_ENTER:
                self.virtual_gamepad.write(ecodes.EV_KEY, ecodes.BTN_START, value)
            case ecodes.KEY_BACKSPACE:
                self.virtual_gamepad.write(ecodes.EV_KEY, ecodes.BTN_SELECT, value)
            # L1 / R1
            case ecodes.KEY_Q:
                self.virtual_gamepad.write(ecodes.EV_KEY, ecodes.BTN_TL, value)
            case ecodes.KEY_E:
                self.virtual_gamepad.write(ecodes.EV_KEY, ecodes.BTN_TR, value)
            # L2 / R2
            case ecodes.KEY_1:
                self.virtual_gamepad.write(ecodes.EV_KEY, ecodes.BTN_TL2, value)
            case ecodes.KEY_3:
                self.virtual_gamepad.write(ecodes.EV_KEY, ecodes.BTN_TR2, value)
            case _:
                return
        self.virtual_gamepad.syn()