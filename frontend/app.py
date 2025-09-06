import streamlit as st
import requests

API_URL = "http://host.docker.internal:8000"

st.title("📝 Your To-Do List")

def get_tasks():
    return requests.get(f"{API_URL}/tasks").json()

def add_task(title):
    requests.post(f"{API_URL}/tasks", params={"title": title})

def delete_task(task_id):
    requests.delete(f"{API_URL}/tasks/{task_id}")

def toggle_task(task_id):
    requests.put(f"{API_URL}/tasks/{task_id}/toggle")
def update_task(task_id, new_title):
    requests.put(f"{API_URL}/tasks/{task_id}", params={"title": new_title})

# Add Task
new_task = st.text_input("New Task",placeholder="Enter your task here...")
if st.button("Add Task"):
    if new_task.strip():
        add_task(new_task)
        st.rerun()

# Display Tasks
tasks = get_tasks()
st.subheader("Your Tasks")

for task in tasks:
    col1, col2, col3, col4 = st.columns([4, 1.6, 1, 1])
    edit_mode = st.session_state.get(f"edit_mode_{task['id']}", False)
    if edit_mode:
        new_title = col1.text_input("Edit Task", value=task['title'], key=f"edit-title-{task['id']}")
        if col2.button("Save", key=f"save-{task['id']}"):
            update_task(task["id"], new_title)
            st.session_state[f"edit_mode_{task['id']}"] = False
            st.rerun()
        if col3.button("Cancel", key=f"cancel-{task['id']}"):
            st.session_state[f"edit_mode_{task['id']}"] = False
            st.rerun()
        col4.write("")
    else:
        col1.write(f"{task['title']} {'✅' if task['completed'] else '❌'}")
        toggle_label = "✅ Completed" if not task['completed'] else "❌ Not Done"
        if col2.button(toggle_label, key=f"toggle-{task['id']}"):
            toggle_task(task["id"])
            st.rerun()
        if col3.button("Delete", key=f"delete-{task['id']}"):
            delete_task(task["id"])
            st.rerun()
        if col4.button("Edit", key=f"edit-{task['id']}"):
            st.session_state[f"edit_mode_{task['id']}"] = True
            st.rerun()
