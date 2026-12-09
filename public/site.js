const filters = document.querySelector('.filters');

if (filters) {
  const buttons = [...filters.querySelectorAll('button')];
  const projects = [...document.querySelectorAll('[data-genres]')];
  const status = document.querySelector('#filter-status');

  filters.hidden = false;
  filters.addEventListener('click', (event) => {
    const selected = event.target.closest('[data-filter]');
    if (!selected) return;

    const category = selected.dataset.filter;
    let visible = 0;
    for (const project of projects) {
      project.hidden = Boolean(category) && !project.dataset.genres.split('|').includes(category);
      if (!project.hidden) visible += 1;
    }

    for (const button of buttons) {
      button.setAttribute('aria-pressed', String(button === selected));
    }
    status.textContent = visible === 1 ? status.dataset.single : status.dataset.many.replace('{count}', visible);
  });
}

const carousel = document.querySelector('.hero-slider');

if (carousel) {
  const slides = [...carousel.querySelectorAll('.hero-media')];
  const controls = carousel.querySelector('.hero-controls');
  const dots = [...controls.querySelectorAll('[data-slide]')];
  const announcement = carousel.querySelector('.hero-status');
  let active = 0;

  controls.hidden = slides.length < 2;
  controls.addEventListener('click', (event) => {
    const button = event.target.closest('button');
    if (!button) return;

    const selected = button.hasAttribute('data-slide')
      ? Number(button.dataset.slide)
      : (active + Number(button.dataset.step) + slides.length) % slides.length;

    if (selected === active) return;
    slides[active].hidden = true;
    dots[active].setAttribute('aria-pressed', 'false');
    active = selected;
    slides[active].hidden = false;
    dots[active].setAttribute('aria-pressed', 'true');
    announcement.textContent = slides[active].querySelector('strong').textContent;
  });
}
