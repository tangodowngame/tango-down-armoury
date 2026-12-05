import os
import sys

sys.path.insert(0, os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                                 "..", "..", "..", "lib")))

import gadget_primitives

if __name__ == "__main__":
    gadget_primitives.build('breaching_charge')
