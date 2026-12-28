abbrev In := List UInt8
abbrev Out := Option (List UInt8)
def valid (x : In) : Bool := x.length == 16
