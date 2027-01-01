(function (root) {
  const files = new Set(['index.html', 'style.css', 'distill.css', 'distill-data.js', 'distill.js',
    'course.js', 'library-data.js', 'app.js', 'study-sync.js']);
  const selected = path => files.has(path) || path.startsWith('lesson-assets/') || path.startsWith('comparative-assets/');
  const sha = value => typeof value === 'string' && /^[0-9a-f]{40}$/.test(value);

  function compare(manifest, tree) {
    if (!manifest || manifest.schema !== 1 || !manifest.files || !tree || tree.truncated ||
        !Array.isArray(tree.tree)) throw Error('资源清单缺失或远程目录不完整');
    const local = manifest.files;
    if ([...files].some(path => !sha(local[path])) ||
        Object.entries(local).some(([path, hash]) => !selected(path) || !sha(hash)) ||
        !Object.keys(local).some(p => p.startsWith('lesson-assets/')) ||
        !Object.keys(local).some(p => p.startsWith('comparative-assets/'))) throw Error('本地资源清单无效');
    const remote = {};
    for (const entry of tree.tree) {
      if (!entry.path.startsWith('study-room/')) continue;
      const path = entry.path.slice('study-room/'.length);
      if (!selected(path) || entry.type === 'tree') continue;
      if (entry.type !== 'blob' || !sha(entry.sha) || Object.hasOwn(remote, path)) throw Error('远程资源清单无效');
      remote[path] = entry.sha;
    }
    if ([...files].some(path => !remote[path])) throw Error('远程资源清单不完整');
    const changed = Object.keys(local).filter(path => remote[path] !== local[path]);
    const added = Object.keys(remote).filter(path => !Object.hasOwn(local, path));
    return { match: changed.length === 0 && added.length === 0, changed, added };
  }

  root.StudySync = { compare };
  if (typeof document === 'undefined') return;
  document.addEventListener('DOMContentLoaded', () => {
    document.querySelectorAll('.tc-lesson').forEach(lesson => {
      const input = lesson.querySelector('.tc-response');
      const button = lesson.querySelector('.tc-reveal');
      const answer = lesson.querySelector('.tc-answer');
      if (!input || !button || !answer) return;
      input.addEventListener('input', () => { button.disabled = !input.value.trim(); });
      button.addEventListener('click', () => {
        if (!input.value.trim()) return;
        answer.hidden = false;
        input.readOnly = true;
        button.disabled = true;
        button.textContent = '已揭晓';
      });
    });
  });
})(window);
