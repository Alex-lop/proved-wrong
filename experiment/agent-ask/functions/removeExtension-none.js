import { extname } from 'node:path';

export function removeExtension(fileName) {
  const extension = extname(fileName);
  return extension ? fileName.slice(0, -extension.length) : fileName;
}
