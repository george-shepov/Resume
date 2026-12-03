const root = document.documentElement;
const theme = document.getElementById('themeToggle');

function setTheme(value) {
  root.dataset.theme = value;
  theme.setAttribute('aria-label', `Switch to ${value === 'light' ? 'dark' : 'light'} theme`);
}

let savedTheme;
try { savedTheme = localStorage.getItem('resume-theme'); } catch { /* Theme remains available per visit. */ }
setTheme(savedTheme === 'light' || savedTheme === 'dark'
  ? savedTheme : (matchMedia('(prefers-color-scheme: light)').matches ? 'light' : 'dark'));
theme.hidden = false;
theme.addEventListener('click', () => {
  const next = root.dataset.theme === 'light' ? 'dark' : 'light';
  setTheme(next);
  try { localStorage.setItem('resume-theme', next); } catch { /* Storage can be disabled. */ }
});

const filters = document.getElementById('projectFilters');
filters.hidden = false;
const cards = document.querySelectorAll('.project');
const options = filters.querySelectorAll('button');
for (const option of options) {
  option.addEventListener('click', () => {
    for (const sibling of options) sibling.setAttribute('aria-pressed', String(sibling === option));
    for (const card of cards) card.hidden = option.dataset.group !== 'all' && option.dataset.group !== card.dataset.group;
  });
}

const timeline = document.getElementById('timelineToggle');
const roles = [...document.querySelectorAll('.timeline details')];
const allOpen = () => roles.every(role => role.open);
const refreshTimelineButton = () => { timeline.textContent = allOpen() ? 'Collapse all roles' : 'Expand all roles'; };
timeline.hidden = false;
timeline.addEventListener('click', () => {
  const open = !allOpen();
  for (const role of roles) role.open = open;
  refreshTimelineButton();
});
for (const role of roles) role.addEventListener('toggle', refreshTimelineButton);

const print = document.getElementById('printResume');
print.hidden = false;
print.addEventListener('click', () => window.print());
