from storages.backends.s3 import S3Storage

class MediaStorage(S3Storage):
    bucket_name = 'representable-media'

    