/** Form interactions */

document.addEventListener('DOMContentLoaded', () => {
  const deleteBtn = document.querySelector('.btn-delete');
  if (deleteBtn) {
    deleteBtn.addEventListener('click', () => {
      if (confirm('Are you sure you want to delete this shot? This cannot be undone.')) {
        document.getElementById('deleteForm').submit();
      }
    });
  }
});
