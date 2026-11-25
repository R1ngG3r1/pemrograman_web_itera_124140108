import argparse
import sys
from datetime import date

from pyramid.paster import bootstrap, setup_logging
from sqlalchemy.exc import OperationalError

from .. import models


# Menambahkan data awal mahasiswa dan matakuliah jika tabel masih kosong
def setup_models(dbsession):
    if dbsession.query(models.Mahasiswa).first() is None:
        mahasiswa1 = models.Mahasiswa(
            nim='12345',
            nama='Budi Santoso',
            jurusan='Teknik Informatika',
            tanggal_lahir=date(2000, 5, 15),
            alamat='Jl. Merdeka No. 123, Bandung'
        )
        mahasiswa2 = models.Mahasiswa(
            nim='54321',
            nama='Siti Aminah',
            jurusan='Sistem Informasi',
            tanggal_lahir=date(2001, 8, 22),
            alamat='Jl. Mawar No. 45, Jakarta'
        )
        dbsession.add(mahasiswa1)
        dbsession.add(mahasiswa2)

    if dbsession.query(models.Matakuliah).first() is None:
        matakuliah1 = models.Matakuliah(
            kode_mk='IF25-22014',
            nama_mk='Pemrograman Aplikasi Web',
            sks=3,
            semester=7
        )
        matakuliah2 = models.Matakuliah(
            kode_mk='IF25-22016',
            nama_mk='Intelegensi Buatan',
            sks=3,
            semester=5
        )
        matakuliah3 = models.Matakuliah(
            kode_mk='IF25-41029',
            nama_mk='Metodologi Penelitian',
            sks=3,
            semester=5
        )
        dbsession.add(matakuliah1)
        dbsession.add(matakuliah2)
        dbsession.add(matakuliah3)


def parse_args(argv):
    parser = argparse.ArgumentParser()
    parser.add_argument(
        'config_uri',
        help='Configuration file, e.g., development.ini',
    )
    return parser.parse_args(argv[1:])


def main(argv=sys.argv):
    args = parse_args(argv)
    setup_logging(args.config_uri)
    env = bootstrap(args.config_uri)

    try:
        with env['request'].tm:
            dbsession = env['request'].dbsession
            setup_models(dbsession)
    except OperationalError:
        print('''
Pyramid is having a problem using your SQL database.  The problem
might be caused by one of the following things:

1.  You may need to initialize your database tables with `alembic`.
    Check your README.txt for description and try to run it.

2.  Your database server may not be running.  Check that the
    database server referred to by the "sqlalchemy.url" setting in
    your "development.ini" file is running.
            ''')


if __name__ == '__main__':
    main()