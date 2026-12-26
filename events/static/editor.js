const file = document.querySelector('#id_cover_file');
const remove = document.querySelector('#id_remove_cover');
const photo = document.querySelector('#photo');
const fallback = document.querySelector('#fallback');
const original = photo.getAttribute('src');
let url;
function refreshPhoto() {
  if (url) URL.revokeObjectURL(url);
  const selected = file.files[0];
  document.querySelector('#filename').textContent = selected?.name || '';
  url = selected && selected.size <= 5242880 ? URL.createObjectURL(selected) : null;
  const src = !remove?.checked && (url || original);
  photo.hidden = !src;
  fallback.hidden = !!src;
  if (src) photo.src = src;
  else photo.removeAttribute('src');
  file.setCustomValidity(selected?.size > 5242880 ? 'تصویر بزرگ‌تر از ۵ مگابایت است.' : '');
}
file.onchange = () => { if (remove) remove.checked = false; refreshPhoto(); };
if (remove) remove.onchange = () => { if (remove.checked) file.value = ''; refreshPhoto(); };
for (const [field, target, hint] of [['title','title','عنوان رویداد'],['description','copy','توضیحات رویداد']]) {
  const input = document.querySelector('#id_' + field);
  const refresh = () => document.querySelector('#preview-' + target).textContent = input.value || hint;
  input.addEventListener('input', refresh);
  refresh();
}
