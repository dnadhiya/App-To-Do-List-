"""
Aplikasi Daftar Tugas Harian (To-Do List) Berbasis Session State.

Dibangun menggunakan Streamlit dan `st.session_state` untuk menyimpan,
mengelola, memfilter, dan mengekspor daftar tugas harian selama sesi
browser berlangsung tanpa memerlukan database eksternal.
"""

from __future__ import annotations

import csv
import io
import json
from datetime import datetime
from typing import Any
from uuid import uuid4

import streamlit as st

# Konfigurasi halaman utama
st.set_page_config(
    page_title="Daftar Tugas Harian",
    page_icon="✅",
    layout="centered",
)

CATEGORIES = ["Pekerjaan", "Belajar", "Pribadi", "Kesehatan", "Lainnya"]
PRIORITIES = ["Tinggi", "Sedang", "Rendah"]
PRIORITY_BADGE = {
    "Tinggi": "🔴 Tinggi",
    "Sedang": "🟡 Sedang",
    "Rendah": "🟢 Rendah",
}
PRIORITY_ORDER = {"Tinggi": 0, "Sedang": 1, "Rendah": 2}


def init_session_state() -> None:
    """Inisialisasi seluruh variabel `st.session_state` yang dibutuhkan."""
    if "tasks" not in st.session_state:
        st.session_state.tasks: list[dict[str, Any]] = []
    if "editing_task_id" not in st.session_state:
        st.session_state.editing_task_id: str | None = None


def add_task(title: str, category: str, priority: str, notes: str) -> None:
    """Tambahkan tugas baru ke `st.session_state.tasks`."""
    clean_title = title.strip()
    if not clean_title:
        return

    st.session_state.tasks.append(
        {
            "id": str(uuid4()),
            "title": clean_title,
            "category": category,
            "priority": priority,
            "notes": notes.strip(),
            "done": False,
            "created_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
        }
    )


def toggle_task_status(task_id: str) -> None:
    """Ubah status selesai/belum selesai berdasarkan ID tugas."""
    for task in st.session_state.tasks:
        if task["id"] == task_id:
            task["done"] = not task["done"]
            break


def update_task(
    task_id: str, title: str, category: str, priority: str, notes: str
) -> None:
    """Perbarui detail tugas yang sedang diedit."""
    clean_title = title.strip()
    if not clean_title:
        return

    for task in st.session_state.tasks:
        if task["id"] == task_id:
            task["title"] = clean_title
            task["category"] = category
            task["priority"] = priority
            task["notes"] = notes.strip()
            break
    st.session_state.editing_task_id = None


def delete_task(task_id: str) -> None:
    """Hapus satu tugas dari `st.session_state.tasks`."""
    st.session_state.tasks = [
        task for task in st.session_state.tasks if task["id"] != task_id
    ]
    if st.session_state.editing_task_id == task_id:
        st.session_state.editing_task_id = None


def mark_all_done() -> None:
    """Tandai seluruh tugas sebagai selesai."""
    for task in st.session_state.tasks:
        task["done"] = True


def clear_completed_tasks() -> None:
    """Hapus semua tugas yang sudah ditandai selesai."""
    st.session_state.tasks = [
        task for task in st.session_state.tasks if not task["done"]
    ]
    st.session_state.editing_task_id = None


def reset_all_tasks() -> None:
    """Kosongkan seluruh daftar tugas di sesi saat ini."""
    st.session_state.tasks = []
    st.session_state.editing_task_id = None


def tasks_to_csv(tasks: list[dict[str, Any]]) -> str:
    """Konversi daftar tugas menjadi string CSV."""
    output = io.StringIO()
    fieldnames = ["title", "category", "priority", "done", "notes", "created_at"]
    writer = csv.DictWriter(output, fieldnames=fieldnames)
    writer.writeheader()
    for task in tasks:
        writer.writerow(
            {
                "title": task["title"],
                "category": task["category"],
                "priority": task["priority"],
                "done": "Selesai" if task["done"] else "Belum Selesai",
                "notes": task["notes"],
                "created_at": task["created_at"],
            }
        )
    return output.getvalue()


def render_sidebar(tasks: list[dict[str, Any]]) -> tuple[str, str, str, str, str]:
    """Tampilkan panel filter, aksi cepat, dan ekspor data di sidebar."""
    with st.sidebar:
        st.header("Filter & Pencarian")
        search_query = st.text_input(
            "Cari tugas",
            placeholder="Ketik kata kunci...",
        )
        status_filter = st.selectbox(
            "Status",
            ["Semua", "Belum Selesai", "Selesai"],
        )
        category_filter = st.selectbox(
            "Kategori",
            ["Semua"] + CATEGORIES,
        )
        priority_filter = st.selectbox(
            "Prioritas",
            ["Semua"] + PRIORITIES,
        )
        sort_by = st.selectbox(
            "Urutkan berdasarkan",
            ["Terbaru", "Prioritas Tertinggi", "Status (Belum Selesai Dulu)"],
        )

        st.divider()
        st.subheader("Aksi Cepat")
        if tasks:
            col_a, col_b = st.columns(2)
            with col_a:
                st.button(
                    "Selesaikan Semua",
                    on_click=mark_all_done,
                    use_container_width=True,
                )
            with col_b:
                st.button(
                    "Hapus Selesai",
                    on_click=clear_completed_tasks,
                    use_container_width=True,
                )
            st.button(
                "Reset Sesi",
                on_click=reset_all_tasks,
                type="secondary",
                use_container_width=True,
            )

            st.divider()
            st.subheader("Ekspor Daftar Tugas")
            st.download_button(
                label="Unduh CSV",
                data=tasks_to_csv(tasks),
                file_name=f"todo_harian_{datetime.now().strftime('%Y%m%d')}.csv",
                mime="text/csv",
                use_container_width=True,
            )
            st.download_button(
                label="Unduh JSON",
                data=json.dumps(tasks, ensure_ascii=False, indent=2),
                file_name=f"todo_harian_{datetime.now().strftime('%Y%m%d')}.json",
                mime="application/json",
                use_container_width=True,
            )
        else:
            st.caption("Tambahkan tugas terlebih dahulu untuk mengaktifkan aksi & ekspor.")

    return search_query, status_filter, category_filter, priority_filter, sort_by


def filter_and_sort_tasks(
    tasks: list[dict[str, Any]],
    search_query: str,
    status_filter: str,
    category_filter: str,
    priority_filter: str,
    sort_by: str,
) -> list[dict[str, Any]]:
    """Terapkan filter pencarian, status, kategori, prioritas, dan pengurutan."""
    filtered = tasks

    if search_query.strip():
        q = search_query.strip().lower()
        filtered = [
            t
            for t in filtered
            if q in t["title"].lower() or q in t["notes"].lower()
        ]

    if status_filter == "Belum Selesai":
        filtered = [t for t in filtered if not t["done"]]
    elif status_filter == "Selesai":
        filtered = [t for t in filtered if t["done"]]

    if category_filter != "Semua":
        filtered = [t for t in filtered if t["category"] == category_filter]

    if priority_filter != "Semua":
        filtered = [t for t in filtered if t["priority"] == priority_filter]

    if sort_by == "Terbaru":
        filtered = list(reversed(filtered))
    elif sort_by == "Prioritas Tertinggi":
        filtered = sorted(filtered, key=lambda t: PRIORITY_ORDER.get(t["priority"], 99))
    elif sort_by == "Status (Belum Selesai Dulu)":
        filtered = sorted(filtered, key=lambda t: (t["done"], PRIORITY_ORDER.get(t["priority"], 99)))

    return filtered


def main() -> None:
    init_session_state()
    tasks = st.session_state.tasks

    st.title("✅ Daftar Tugas Harian")
    st.caption(
        "Aplikasi To-Do List berbasis **Session State** — data tersimpan selama sesi "
        "browser aktif. Gunakan fitur ekspor di sidebar jika ingin menyimpan salinan."
    )

    # Ringkasan progres
    total_tasks = len(tasks)
    completed_tasks = sum(1 for t in tasks if t["done"])
    pending_tasks = total_tasks - completed_tasks
    completion_ratio = (completed_tasks / total_tasks) if total_tasks > 0 else 0.0

    m1, m2, m3 = st.columns(3)
    m1.metric("Total Tugas", total_tasks)
    m2.metric("Selesai", completed_tasks)
    m3.metric("Belum Selesai", pending_tasks)
    st.progress(completion_ratio, text=f"Progres Harian: {int(completion_ratio * 100)}%")

    st.divider()

    # Form tambah tugas baru
    with st.form("add_task_form", clear_on_submit=True):
        st.subheader("Tambah Tugas Baru")
        title_input = st.text_input(
            "Nama Tugas *",
            placeholder="Contoh: Selesaikan laporan mingguan",
        )
        col1, col2 = st.columns(2)
        with col1:
            category_input = st.selectbox("Kategori", CATEGORIES)
        with col2:
            priority_input = st.selectbox("Prioritas", PRIORITIES, index=1)

        notes_input = st.text_area(
            "Catatan (opsional)",
            placeholder="Tambahkan detail, tenggat waktu, atau langkah kerja...",
            height=68,
        )
        submitted = st.form_submit_button("Tambah Tugas", type="primary", use_container_width=True)

        if submitted:
            if not title_input.strip():
                st.warning("Nama tugas tidak boleh kosong.")
            else:
                add_task(title_input, category_input, priority_input, notes_input)
                st.success("Tugas berhasil ditambahkan ke sesi!")
                st.rerun()

    # Sidebar & daftar tugas terfilter
    search_q, status_f, cat_f, prio_f, sort_by = render_sidebar(tasks)
    visible_tasks = filter_and_sort_tasks(
        tasks, search_q, status_f, cat_f, prio_f, sort_by
    )

    st.subheader(f"Daftar Tugas ({len(visible_tasks)})")

    if not tasks:
        st.info("Belum ada tugas di sesi ini. Mulai dengan menambahkan tugas di atas.")
        return

    if not visible_tasks:
        st.info("Tidak ada tugas yang cocok dengan filter yang dipilih.")
        return

    for task in visible_tasks:
        task_id = task["id"]
        with st.container(border=True):
            if st.session_state.editing_task_id == task_id:
                with st.form(f"edit_form_{task_id}"):
                    edit_title = st.text_input("Nama Tugas", value=task["title"])
                    ec1, ec2 = st.columns(2)
                    with ec1:
                        edit_cat = st.selectbox(
                            "Kategori",
                            CATEGORIES,
                            index=CATEGORIES.index(task["category"]),
                        )
                    with ec2:
                        edit_prio = st.selectbox(
                            "Prioritas",
                            PRIORITIES,
                            index=PRIORITIES.index(task["priority"]),
                        )
                    edit_notes = st.text_area("Catatan", value=task["notes"], height=68)

                    sc1, sc2 = st.columns(2)
                    with sc1:
                        save_edit = st.form_submit_button(
                            "Simpan", type="primary", use_container_width=True
                        )
                    with sc2:
                        cancel_edit = st.form_submit_button(
                            "Batal", use_container_width=True
                        )

                    if save_edit:
                        if not edit_title.strip():
                            st.warning("Nama tugas tidak boleh kosong.")
                        else:
                            update_task(
                                task_id, edit_title, edit_cat, edit_prio, edit_notes
                            )
                            st.rerun()
                    if cancel_edit:
                        st.session_state.editing_task_id = None
                        st.rerun()
            else:
                col_check, col_body, col_edit, col_del = st.columns([0.08, 0.72, 0.10, 0.10])
                with col_check:
                    st.checkbox(
                        "Selesai",
                        value=task["done"],
                        key=f"chk_{task_id}",
                        on_change=toggle_task_status,
                        args=(task_id,),
                        label_visibility="collapsed",
                    )
                with col_body:
                    title_display = (
                        f"~~{task['title']}~~" if task["done"] else f"**{task['title']}**"
                    )
                    st.markdown(title_display)
                    st.caption(
                        f"{PRIORITY_BADGE.get(task['priority'], task['priority'])} • "
                        f"📁 {task['category']} • 🕒 {task['created_at']}"
                    )
                    if task["notes"]:
                        st.write(task["notes"])
                with col_edit:
                    if st.button("✏️", key=f"edit_{task_id}", help="Edit tugas"):
                        st.session_state.editing_task_id = task_id
                        st.rerun()
                with col_del:
                    st.button(
                        "🗑️",
                        key=f"del_{task_id}",
                        help="Hapus tugas",
                        on_click=delete_task,
                        args=(task_id,),
                    )


if __name__ == "__main__":
    main()