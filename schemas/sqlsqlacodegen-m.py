# 这个文件似乎是一个命令行脚本，用于从数据库生成SQLAlchemy模型
# 实际上sqlacodegen应该作为命令行工具运行，而不是作为Python模块导入
# 因此这里不需要import语句，而是应该写成注释说明如何使用

"""
使用sqlacodegen自动生成SQLAlchemy模型的命令
请在终端中执行以下命令：

sqlacodegen mysql+pymysql://root:password@localhost/mydb > models.py

注意替换数据库连接信息：
- root: 数据库用户名
- password: 数据库密码
- localhost: 数据库地址
- mydb: 数据库名称
"""


"""
使用sqlacodegen工具, 自动生成ORM模型类
安装包: pip install sqlacodegen
sqlacodegen 数据库连接URL --tables 表1,表2 --outfile 导出ORM文件名.py
"""
import subprocess
import os

# db_name = "orm_db"
db_name = "news_app"
db_url = f"mysql+pymysql://root:666666@localhost:3306/{db_name}"
out_file = f"{db_name}.py"
out_file_backup = f"{db_name}_backup.py"
# tables_str = "books,characters"  # 多个表名用逗号隔开, 不要有空格
tables_str = "news,news_category,related_news"  # 多个表名用逗号隔开, 不要有空格


def generate_orm_models():
    """
    统一生成ORM模型文件，优先使用subprocess方式，失败时回退到os.system
    """
    command = f"sqlacodegen {db_url} --tables {tables_str} --outfile {out_file}"

    # 首先尝试使用subprocess方式（更安全，可以捕获错误）
    try:
        output = subprocess.check_output(
            command,
            shell=True,
            stderr=subprocess.STDOUT,
            text=True
        )
        print("执行成功:")
        print(output)
        return True
    except subprocess.CalledProcessError as e:
        print(f"subprocess方式执行失败: {e.output}")
        print("正在尝试使用os.system方式...")

        # subprocess失败时，使用os.system作为备选方案
        try:
            exit_code = os.system(command.replace(out_file, out_file_backup))  # 避免覆盖已存在的文件
            if exit_code == 0:
                print("os.system方式执行成功")
                return True
            else:
                print(f"os.system方式也执行失败，退出码: {exit_code}")
                return False
        except Exception as ex:
            print(f"os.system方式发生异常: {ex}")
            return False
    except Exception as e:
        print(f"发生未预期的异常: {e}")
        return False


if __name__ == "__main__":
    success = generate_orm_models()
    if not success:
        print("两个方式都失败了，请检查sqlacodegen是否安装以及数据库连接是否正常")