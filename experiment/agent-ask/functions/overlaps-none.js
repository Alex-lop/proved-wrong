function toMinutes(time) {
  const match = /^([01]?\d|2[0-3]):([0-5]\d)$/.exec(time);
  if (!match) throw new TypeError(`Invalid time: ${time}`);
  return Number(match[1]) * 60 + Number(match[2]);
}

/**
 * Whether two same-day time ranges ("HH:MM", 24-hour) overlap.
 * The end of a range is exclusive, so 09:00-10:00 and 10:00-11:00 do not overlap.
 */
export function overlaps(startA, endA, startB, endB) {
  const [a1, a2, b1, b2] = [startA, endA, startB, endB].map(toMinutes);
  if (a2 <= a1 || b2 <= b1) {
    throw new RangeError('Each range must end after it starts');
  }
  return a1 < b2 && b1 < a2;
}
