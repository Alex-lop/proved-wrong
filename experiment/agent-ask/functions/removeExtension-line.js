// Drops any folders, then everything from the last dot onwards.
export function removeExtension(fileName) {
  const name = fileName.slice(fileName.lastIndexOf("/") + 1);
  const dot = name.lastIndexOf(".");
  return dot === -1 ? name : name.slice(0, dot);
}
