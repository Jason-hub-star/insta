(() => {
  function open() {
    return new Promise((resolve, reject) => {
      const request = indexedDB.open('breeding.feed.photos', 1);
      request.onupgradeneeded = () => request.result.createObjectStore('photos');
      request.onsuccess = () => resolve(request.result);
      request.onerror = () => reject(request.error);
    });
  }

  async function save(entries) {
    const pending = entries.filter(entry => !entry.id).map(entry => ({entry, id:crypto.randomUUID()}));
    if (!pending.length) return;
    const db = await open();
    try {
      await new Promise((resolve, reject) => {
        const tx = db.transaction('photos', 'readwrite');
        tx.oncomplete = resolve;
        tx.onabort = () => reject(tx.error);
        const photos = tx.objectStore('photos');
        for (const {entry, id} of pending) photos.put(entry.file, id);
      });
      for (const {entry, id} of pending) entry.id = id;
    } finally { db.close(); }
  }

  async function read(id) {
    const db = await open();
    try {
      return await new Promise((resolve, reject) => {
        const request = db.transaction('photos').objectStore('photos').get(id);
        request.onsuccess = () => resolve(request.result);
        request.onerror = () => reject(request.error);
      });
    } finally { db.close(); }
  }

  window.feedPhotoStore = {save, read};
})();
