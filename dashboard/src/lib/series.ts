export function toggleHidden(prev: string[], name: string) {
  return prev.includes(name) ? [] : prev.length ? prev : [name];
}
