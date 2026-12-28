export function joinNames(names) {
  const list = names.filter((name) => name.trim() !== "");
  if (list.length <= 2) return list.join(" and ");
  return `${list.slice(0, -1).join(", ")}, and ${list.at(-1)}`;
}
