abbrev In := List Char
abbrev Out := List Char
def valid (x : In) : Bool := (x.take 1).all (fun c => decide (c.toNat < 128))
