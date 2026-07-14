const app = {
    editingContactId: null,
    isSearching: false,

    async init() {
        try {
            const res = await fetch('/auth/me');
            if (res.ok) {
                const user = await res.json();
                this.toggleUI(true, user.username);
                this.loadDashboardData();
            } else {
                this.toggleUI(false);
            }
        } catch (e) {
            this.toggleUI(false);
        }
        this.loadActiveUsers();
    },

    toggleUI(isAuth, username = '') {
        document.getElementById('auth-section').style.display = isAuth ? 'none' : 'block';
        document.getElementById('dashboard-section').style.display = isAuth ? 'block' : 'none';
        if (isAuth) {
            document.getElementById('user-display').innerText = username;
        }
    },

    async login() {
        const u = document.getElementById('username').value;
        const p = document.getElementById('password').value;

        if (!u.trim() || !p.trim()) {
            alert('사용자명과 비밀번호를 입력해주세요.');
            return;
        }

        const res = await fetch('/auth/login', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ username: u, password: p })
        });
        if (res.ok) {
            this.init();
        } else if (res.status === 422) {
            alert('입력값이 올바르지 않습니다.');
        } else {
            alert('로그인에 실패했습니다. (보안 정책에 따라 상세 정보가 비공개 처리되었습니다)');
        }
    },

    async signup() {
        const u = document.getElementById('username').value;
        const p = document.getElementById('password').value;

        if (!u.trim()) {
            alert('사용자명을 입력해주세요.');
            return;
        }
        if (!p.trim()) {
            alert('비밀번호를 입력해주세요.');
            return;
        }
        if (!/^[a-z0-9]{4,20}$/.test(u)) {
            alert('사용자명은 영문 소문자·숫자 4~20자여야 합니다.');
            return;
        }
        if (p.length < 4 || p.length > 20) {
            alert('비밀번호는 4~20자여야 합니다.');
            return;
        }

        const res = await fetch('/auth/signup', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ username: u, password: p })
        });
        if (res.status === 201) {
            alert('회원가입 완료! (기본 카테고리 3종 시딩 처리 완료)');
            const username = u;
            document.getElementById('username').value = '';
            document.getElementById('password').value = '';
            this.loadActiveUsers();
            setTimeout(() => {
                document.getElementById('username').value = username;
                document.getElementById('password').value = p;
                this.login();
            }, 500);
        } else if (res.status === 409) {
            alert('중복된 사용자명입니다.');
        } else {
            const err = await res.json();
            alert(`회원가입 실패: ${err.detail || '알 수 없는 오류'}`);
        }
    },

    async logout() {
        await fetch('/auth/logout', { method: 'POST' });
        this.toggleUI(false);
        this.loadActiveUsers();
    },

    async loadActiveUsers() {
        const res = await fetch('/auth/active');
        if (res.ok) {
            const users = await res.json();
            const listEl = document.getElementById('active-users-list');
            listEl.innerHTML = '';

            if(users.length === 0) {
                const mocks = ["일론 머스크", "젠슨 황", "빌 게이츠", "도널드 트럼프", "리오넬 메시"];
                mocks.forEach(m => {
                    listEl.innerHTML += `<li class="user-item"><span class="avatar"></span>${m}</li>`;
                });
                return;
            }
            users.forEach(u => {
                listEl.innerHTML += `<li class="user-item"><span class="avatar"></span>${u.username}</li>`;
            });
        }
    },

    async loadDashboardData() {
        const catRes = await fetch('/categories');
        const categories = await catRes.json();

        const catBox = document.getElementById('category-box');
        const selectBox = document.getElementById('contact-cat-select');
        const searchCatSelect = document.getElementById('search-category');
        catBox.innerHTML = '';
        selectBox.innerHTML = '';
        searchCatSelect.innerHTML = '<option value="">카테고리 필터</option>';

        categories.forEach(c => {
            catBox.innerHTML += `<div class="data-item">
                <span>${c.name}</span>
                <div style="display:flex; gap:3px;">
                    <button onclick="app.editCategory(${c.id}, '${c.name}')" style="background:none; border:none; color:skyblue; cursor:pointer; font-size:12px;">수정</button>
                    <button onclick="app.deleteCategory(${c.id})" style="background:none; border:none; color:red; cursor:pointer; font-size:12px;">삭제</button>
                </div>
            </div>`;
            selectBox.innerHTML += `<option value="${c.id}">${c.name}</option>`;
            searchCatSelect.innerHTML += `<option value="${c.id}">${c.name}</option>`;
        });

        const searchName = document.getElementById('search-name')?.value || '';
        const searchCatId = document.getElementById('search-category')?.value || '';
        const url = `/contacts?${searchName ? `name=${searchName}` : ''}${searchCatId ? `${searchName ? '&' : ''}category_id=${searchCatId}` : ''}`;

        const contactRes = await fetch(url);
        const contactData = await contactRes.json();
        const contactBox = document.getElementById('contact-box');
        contactBox.innerHTML = '';

        if (contactData.items.length === 0) {
            contactBox.innerHTML = '<div style="padding: 20px; text-align: center; color: rgba(255,255,255,0.5);">연락처가 없습니다.</div>';
            return;
        }

        contactData.items.forEach(c => {
            contactBox.innerHTML += `<div class="data-item" style="display:flex; justify-content:space-between; align-items:center;">
                <span style="flex:1;"><b>[${c.category_name}]</b> ${c.name} / ${c.phone} / ${c.address}</span>
                <div style="display: flex; gap: 5px;">
                    <button onclick="app.editContact(${c.id}, '${c.name}', '${c.phone}', '${c.address}', ${c.category_id})" style="background:none; border:none; color:skyblue; cursor:pointer; font-size:12px;">수정</button>
                    <button onclick="app.deleteContact(${c.id})" style="background:none; border:none; color:orange; cursor:pointer; font-size:12px;">삭제</button>
                </div>
            </div>`;
        });
    },

    async addCategory() {
        const name = document.getElementById('new-cat-name').value;
        if (!name.trim()) {
            alert('카테고리명을 입력해주세요.');
            return;
        }
        if (name.length > 10) {
            alert('카테고리명은 10자 이하여야 합니다.');
            return;
        }

        this.disableButton('cat-add-btn');

        const method = this.editingCategoryId ? 'PATCH' : 'POST';
        const url = this.editingCategoryId ? `/categories/${this.editingCategoryId}` : '/categories';

        const res = await fetch(url, {
            method: method,
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ name })
        });

        this.enableButton('cat-add-btn');

        if (res.ok) {
            document.getElementById('new-cat-name').value = '';
            document.getElementById('cat-add-btn').innerText = '추가';
            this.editingCategoryId = null;
            this.loadDashboardData();
        } else {
            const err = await res.json();
            alert(`오류: ${err.detail}`);
        }
    },

    editingCategoryId: null,

    editCategory(id, name) {
        document.getElementById('new-cat-name').value = name;
        document.getElementById('cat-add-btn').innerText = '수정';
        this.editingCategoryId = id;
    },

    async deleteCategory(id) {
        if (!confirm('정말 삭제하시겠습니까?')) return;
        const res = await fetch(`/categories/${id}`, { method: 'DELETE' });
        if (res.ok) {
            this.loadDashboardData();
        } else {
            const err = await res.json();
            alert(`삭제 거부: ${err.detail}`);
        }
    },

    async addContact() {
        const name = document.getElementById('contact-name').value;
        const phone = document.getElementById('contact-phone').value;
        const address = document.getElementById('contact-address').value;
        const category_id = parseInt(document.getElementById('contact-cat-select').value);

        if (!name.trim()) {
            alert('이름을 입력해주세요.');
            return;
        }
        if (!phone.trim()) {
            alert('전화번호를 입력해주세요.');
            return;
        }
        if (!address.trim()) {
            alert('주소를 입력해주세요.');
            return;
        }
        if (phone.length !== 11 || !/^010\d{8}$/.test(phone)) {
            alert('전화번호는 010으로 시작하는 11자리여야 합니다. (예: 01012345678)');
            return;
        }
        if (name.length > 5) {
            alert('이름은 5자 이하여야 합니다.');
            return;
        }
        if (address.length > 100) {
            alert('주소는 100자 이하여야 합니다.');
            return;
        }

        this.disableButton('add-btn');

        const method = this.editingContactId ? 'PATCH' : 'POST';
        const url = this.editingContactId ? `/contacts/${this.editingContactId}` : '/contacts';

        const res = await fetch(url, {
            method: method,
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ name, phone, address, category_id })
        });

        this.enableButton('add-btn');

        if (res.ok) {
            this.clearContactForm();
            this.loadDashboardData();
        } else {
            const err = await res.json();
            alert(`오류: ${err.detail}`);
        }
    },

    editContact(id, name, phone, address, catId) {
        document.getElementById('contact-name').value = name;
        document.getElementById('contact-phone').value = phone;
        document.getElementById('contact-address').value = address;
        document.getElementById('contact-cat-select').value = catId;
        document.getElementById('add-btn').innerText = '연락처 수정';
        this.editingContactId = id;
        document.getElementById('contact-name').focus();
    },

    clearContactForm() {
        document.getElementById('contact-name').value = '';
        document.getElementById('contact-phone').value = '';
        document.getElementById('contact-address').value = '';
        document.getElementById('add-btn').innerText = '연락처 저장';
        document.getElementById('cat-add-btn').innerText = '추가';
        this.editingContactId = null;
        this.editingCategoryId = null;
    },

    async deleteContact(id) {
        if (!confirm('정말 삭제하시겠습니까?')) return;
        const res = await fetch(`/contacts/${id}`, { method: 'DELETE' });
        if(res.ok) {
            this.loadDashboardData();
        } else {
            const err = await res.json();
            alert(`삭제 실패: ${err.detail}`);
        }
    },

    filterContacts() {
        this.loadDashboardData();
    },

    clearSearch() {
        document.getElementById('search-name').value = '';
        document.getElementById('search-category').value = '';
        this.loadDashboardData();
    },

    disableButton(btnId) {
        const btn = document.getElementById(btnId);
        btn.disabled = true;
        btn.style.opacity = '0.5';
    },

    enableButton(btnId) {
        const btn = document.getElementById(btnId);
        btn.disabled = false;
        btn.style.opacity = '1';
    }
};

window.onload = () => app.init();
