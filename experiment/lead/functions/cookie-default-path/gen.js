// Inputs for defaultPath: one string.
exports.gen = (rand) => {
  const int = (n) => Math.floor(rand() * n);
  const pick = (a) => a[int(a.length)];
  if (rand() < 0.5) return Array.from({ length: int(4) }, () => pick(['/', '/', 'a', 'b'])).join('');
  const part = () => pick(['', '', 'a', 'b', 'bank', 'login', 'index.html', '.', '..', ' ', '%2F', '\\', 'a?q=1', '#x', '\u00e9', '\u{1f600}', '\n']);
  const body = Array.from({ length: 1 + int(5) }, part).join('/');
  return (rand() < 0.85 ? '/' : pick(['', ' ', '\\', '.', 'http:/'])) + body + (rand() < 0.3 ? '/' : '');
};

exports.valid = () => true;
