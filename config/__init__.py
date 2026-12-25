"""پیکربندی اصلی پروژه Django."""

# اگر mysqlclient روی هاست نصب نشود ولی PyMySQL نصب باشد، از PyMySQL به‌جای آن استفاده می‌شود.
# (روی بعضی هاست‌های اشتراکی کامپایل mysqlclient ممکن نیست.)
try:
    import MySQLdb  # noqa: F401
except ImportError:
    try:
        import pymysql
    except ImportError:
        pass
    else:
        pymysql.version_info = (2, 2, 1, "final", 0)
        pymysql.install_as_MySQLdb()
