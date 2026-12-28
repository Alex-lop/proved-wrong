const Money = require('./original.js')
// whole cents in and out; the library's own converters make and read its "1.02" text
// BigInt only writes the number out in plain digits: String(1e21) would be "1e+21"
exports.run = (cents) => {
  try { return Number(Money.amountToCents(Money.roundUpTo5Cents(Money.centsToAmount(String(BigInt(cents)))))) } catch { return null }
}
