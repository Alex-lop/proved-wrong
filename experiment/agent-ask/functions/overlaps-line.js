const TIME = /^([01]\d|2[0-3]):[0-5]\d$/;

function checkRange(start, end) {
  for (const time of [start, end]) {
    if (typeof time !== 'string' || !TIME.test(time)) {
      throw new TypeError(`Invalid time: ${JSON.stringify(time)} (expected "HH:MM")`);
    }
  }
  if (end <= start) {
    throw new RangeError(`End ${end} must be after start ${start}`);
  }
}

// Ranges that only touch (one ends as the other starts) do not overlap.
export function overlaps(startA, endA, startB, endB) {
  checkRange(startA, endA);
  checkRange(startB, endB);
  // Zero-padded "HH:MM" strings sort in time order.
  return startA < endB && startB < endA;
}
