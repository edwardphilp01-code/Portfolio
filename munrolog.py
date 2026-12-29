"""A small local Munro hiking log.

Examples:
	python munro_log.py add "Ben Nevis" 2025-06-14 --comment "Clear skies" \
		--photo summit.jpg --gpx ben-nevis.gpx
	python munro_log.py list
	python munro_log.py view 1

Photo and GPX files are referenced by path; they are not copied.
"""

import argparse
import json
import sqlite3
from pathlib import Path

DATABASE = Path(__file__).with_name("munro_log.db")


def connect():
	db = sqlite3.connect(DATABASE)
	db.row_factory = sqlite3.Row
	db.execute("""CREATE TABLE IF NOT EXISTS hikes (
		id INTEGER PRIMARY KEY AUTOINCREMENT,
		munro TEXT NOT NULL,
		hike_date TEXT NOT NULL,
		comments TEXT NOT NULL DEFAULT '',
		photos TEXT NOT NULL DEFAULT '[]',
		gpx_file TEXT NOT NULL DEFAULT ''
	)""")
	return db


def add_hike(args):
	with connect() as db:
		cursor = db.execute(
			"INSERT INTO hikes (munro, hike_date, comments, photos, gpx_file) "
			"VALUES (?, ?, ?, ?, ?)",
			(args.munro, args.date, args.comment, json.dumps(args.photo), args.gpx or ""),
		)
	print(f"Added hike #{cursor.lastrowid}: {args.munro} ({args.date})")


def list_hikes(_args):
	with connect() as db:
		hikes = db.execute(
			"SELECT id, munro, hike_date FROM hikes ORDER BY hike_date DESC, id DESC"
		).fetchall()
	if not hikes:
		print("No hikes logged yet.")
		return
	for hike in hikes:
		print(f"#{hike['id']}  {hike['hike_date']}  {hike['munro']}")


def view_hike(args):
	with connect() as db:
		hike = db.execute("SELECT * FROM hikes WHERE id = ?", (args.id,)).fetchone()
	if hike is None:
		print(f"No hike found with ID {args.id}.")
		return
	print(f"#{hike['id']} {hike['munro']} — {hike['hike_date']}")
	print(f"Comments: {hike['comments'] or '(none)'}")
	photos = json.loads(hike['photos'])
	print("Photos:")
	for photo in photos:
		print(f"  {photo}")
	if not photos:
		print("  (none)")
	print(f"GPX route: {hike['gpx_file'] or '(none)'}")


def main():
	parser = argparse.ArgumentParser(description="Track Munro hikes, photos, comments, and GPX routes.")
	commands = parser.add_subparsers(dest="command", required=True)

	add = commands.add_parser("add", help="log a hike")
	add.add_argument("munro", help="Munro name")
	add.add_argument("date", help="hike date (for example, 2025-06-14)")
	add.add_argument("--comment", default="", help="notes about the hike")
	add.add_argument("--photo", action="append", default=[], help="photo path; repeat to add more")
	add.add_argument("--gpx", help="path to the GPX route file")
	add.set_defaults(func=add_hike)

	show = commands.add_parser("list", help="list logged hikes")
	show.set_defaults(func=list_hikes)
	detail = commands.add_parser("view", help="show a hike's comments, photos, and GPX path")
	detail.add_argument("id", type=int, help="hike ID shown by list")
	detail.set_defaults(func=view_hike)

	args = parser.parse_args()
	args.func(args)


if __name__ == "__main__":
	main()
