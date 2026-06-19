"""Simple CLI job application tracker."""

from tracker import (
    add_application,
    filter_active,
    filter_rejected,
    get_date,
    load_applications,
    save_applications,
    search_by_company,
    sort_by_date,
)


def show_applications(apps: list[dict], title: str) -> None:
    print(f"\n{title}")
    print("-" * len(title))
    if not apps:
        print("No applications found.")
        return
    for i, app in enumerate(apps, 1):
        print(f"{i}. {app['company']} — {app['role']} ({get_date(app)}, {app['status']})")
        if app.get("notes"):
            print(f"   {app['notes']}")


def add_new() -> None:
    print("\nAdd new application")
    try:
        app = add_application(
            input("Company: "),
            input("Role: "),
            input("Date applied (YYYY-MM-DD): "),
            input("Status (Active/Under Review/Rejected): "),
            input("Notes (optional): "),
        )
    except ValueError as err:
        print(f"Error: {err}")
        return

    apps = load_applications()
    apps.append(app)
    save_applications(apps)
    print("Application added.")


def main() -> None:
    while True:
        print("\nJob Application Tracker")
        print("1. View active applications")
        print("2. View rejected applications")
        print("3. Search by company")
        print("4. Add new application")
        print("5. Exit")

        choice = input("Choose an option: ").strip()

        if choice == "1":
            show_applications(sort_by_date(filter_active(load_applications())), "Active (newest first)")
        elif choice == "2":
            show_applications(sort_by_date(filter_rejected(load_applications())), "Rejected (newest first)")
        elif choice == "3":
            query = input("Company name: ").strip()
            apps = sort_by_date(search_by_company(load_applications(), query))
            show_applications(apps, f"Results for '{query}'")
        elif choice == "4":
            add_new()
        elif choice == "5":
            print("Goodbye.")
            break
        else:
            print("Invalid choice. Enter 1-5.")


if __name__ == "__main__":
    main()
