from pyramid.httpexceptions import (
    HTTPBadRequest,
    HTTPNotFound,
)
from pyramid.view import view_config

from ..models import Matakuliah


# Memeriksa nilai berupa bilangan bulat lebih dari nol
def is_positive_int(value):
    return (isinstance(value, int) and not isinstance(value, bool)
            and value > 0)


# Memvalidasi payload matakuliah, mengembalikan pesan error atau None
def validate_payload(json_data, partial=False):
    if not isinstance(json_data, dict):
        return 'Body request harus berupa objek JSON'

    for field in ('kode_mk', 'nama_mk', 'sks', 'semester'):
        if field not in json_data:
            if partial:
                continue
            return f'Field {field} wajib diisi!'
        if json_data[field] in (None, ''):
            return f'Field {field} wajib diisi!'

    for field in ('kode_mk', 'nama_mk'):
        if field in json_data and not isinstance(json_data[field], str):
            return f'Field {field} harus berupa teks'

    for field in ('sks', 'semester'):
        if field in json_data and not is_positive_int(json_data[field]):
            return f'Field {field} harus berupa bilangan bulat lebih dari 0'

    return None


# Menampilkan seluruh daftar matakuliah
@view_config(route_name='matakuliah_list', renderer='json')
def matakuliah_list(request):
    dbsession = request.dbsession
    matakuliahs = dbsession.query(Matakuliah).order_by(
        Matakuliah.id.asc()).all()
    return {'matakuliahs': [m.to_dict() for m in matakuliahs]}


# Menampilkan detail satu matakuliah berdasarkan ID
@view_config(route_name='matakuliah_detail', renderer='json')
def matakuliah_detail(request):
    dbsession = request.dbsession
    matakuliah_id = request.matchdict['id']
    matakuliah = dbsession.query(Matakuliah).filter_by(
        id=matakuliah_id).first()

    if matakuliah is None:
        return HTTPNotFound(json_body={
            'error': f'Matakuliah dengan ID {matakuliah_id} tidak ditemukan'
        })

    return {'matakuliah': matakuliah.to_dict()}


# Menambahkan data matakuliah baru
@view_config(route_name='matakuliah_add', request_method='POST',
             renderer='json')
def matakuliah_add(request):
    try:
        json_data = request.json_body
    except ValueError:
        return HTTPBadRequest(json_body={
            'error': 'Body request harus berupa JSON yang valid'
        })

    error = validate_payload(json_data)
    if error:
        return HTTPBadRequest(json_body={'error': error})

    dbsession = request.dbsession
    kode_mk = json_data['kode_mk']
    if dbsession.query(Matakuliah).filter_by(kode_mk=kode_mk).first():
        return HTTPBadRequest(json_body={
            'error': f'Kode matakuliah {kode_mk} sudah digunakan'
        })

    matakuliah = Matakuliah(
        kode_mk=kode_mk,
        nama_mk=json_data['nama_mk'],
        sks=json_data['sks'],
        semester=json_data['semester']
    )
    dbsession.add(matakuliah)
    dbsession.flush()

    return {'success': True, 'matakuliah': matakuliah.to_dict()}


# Mengubah data matakuliah yang sudah ada
@view_config(route_name='matakuliah_update', request_method='PUT',
             renderer='json')
def matakuliah_update(request):
    dbsession = request.dbsession
    matakuliah_id = request.matchdict['id']
    matakuliah = dbsession.query(Matakuliah).filter_by(
        id=matakuliah_id).first()

    if matakuliah is None:
        return HTTPNotFound(json_body={
            'error': f'Matakuliah dengan ID {matakuliah_id} tidak ditemukan'
        })

    try:
        json_data = request.json_body
    except ValueError:
        return HTTPBadRequest(json_body={
            'error': 'Body request harus berupa JSON yang valid'
        })

    error = validate_payload(json_data, partial=True)
    if error:
        return HTTPBadRequest(json_body={'error': error})

    if 'kode_mk' in json_data:
        kode_mk = json_data['kode_mk']
        duplikat = dbsession.query(Matakuliah).filter(
            Matakuliah.kode_mk == kode_mk,
            Matakuliah.id != matakuliah.id
        ).first()
        if duplikat:
            return HTTPBadRequest(json_body={
                'error': f'Kode matakuliah {kode_mk} sudah digunakan'
            })

    for field in ('kode_mk', 'nama_mk', 'sks', 'semester'):
        if field in json_data:
            setattr(matakuliah, field, json_data[field])

    return {'success': True, 'matakuliah': matakuliah.to_dict()}


# Menghapus data matakuliah berdasarkan ID
@view_config(route_name='matakuliah_delete', request_method='DELETE',
             renderer='json')
def matakuliah_delete(request):
    dbsession = request.dbsession
    matakuliah_id = request.matchdict['id']
    matakuliah = dbsession.query(Matakuliah).filter_by(
        id=matakuliah_id).first()

    if matakuliah is None:
        return HTTPNotFound(json_body={
            'error': f'Matakuliah dengan ID {matakuliah_id} tidak ditemukan'
        })

    dbsession.delete(matakuliah)

    return {
        'success': True,
        'message': f'Matakuliah dengan ID {matakuliah_id} berhasil dihapus'
    }