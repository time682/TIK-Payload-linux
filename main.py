import os
import sys
from os import path as o_path
import shutil
import time
import zipfile

LOCALDIR = os.getcwd()
ebinner = LOCALDIR + os.sep + 'bin' + os.sep
PEMFILE = ebinner + 'testkey.pem'
FLAGS_signature_size = 256  #256*8 = 2048位加密

def rmdire(path):
    if o_path.exists(path):
        try:
            shutil.rmtree(path)
        except PermissionError:
            print ('无法删除文件夹，权限被拒绝。')
        else:
            print ("删除项目成功!")
            
            
def cmd_hash(outdir, payloadfile):
    FLAGS_payload_hash_file = outdir + 'payload.hash'
    FLAGS_metadata_hash_file = outdir + 'metadata.hash'
    os.system(
       f"{ebinner}delta_generator "
       f"--in_file={payloadfile} " 
       f"--signature_size={FLAGS_signature_size} "
       f"--out_hash_file={FLAGS_payload_hash_file} "
       f"--out_metadata_hash_file={FLAGS_metadata_hash_file} "
    )
    if not os.path.exists(FLAGS_payload_hash_file):
        input("hash生成错误")
        sys.exit(1)
    print("\033[33mhash生成成功\033[0m")



def cmd_sign(outdir, payloadfile):
    os.system(f'openssl pkeyutl -sign -in {outdir}payload.hash -inkey "{PEMFILE}" -out {outdir}payload.sig')
    os.system(f'openssl pkeyutl -sign -in {outdir}metadata.hash -inkey "{PEMFILE}" -out {outdir}metadata.sig')

    FLAGS_payload_signature_file = outdir + 'payload.sig'
    FLAGS_metadata_signature_file = outdir + 'metadata.sig'
    FLAGS_out_file = outdir + 'payload.bin'
    
    if not os.path.exists(FLAGS_payload_signature_file):
        input("\033[31msig生成失败\033[0m")
        sys.exit(1)
    
    os.system(
       f"{ebinner}delta_generator "
       f"--in_file={payloadfile} " 
       f"--signature_size={FLAGS_signature_size} "
       f"--payload_signature_file={FLAGS_payload_signature_file} "
       f"--metadata_signature_file={FLAGS_metadata_signature_file} "
       f"--out_file={FLAGS_out_file} "
    )
    print("\033[33m已完成对payload的签名\033[0m") 
    

def payloadhash(projectoutpath, binfile):
    propertiesfile = projectoutpath + "payload_properties.txt"
    if os.path.exists(binfile):
        checkcmd = (
            f"{ebinner}delta_generator "
            f"--in_file={binfile} "
            f"--properties_file={propertiesfile}"
        )
        os.system(checkcmd)
    else:
        input("\033[31mpayload_properties.txt生成失败\033[0m")
        sys.exit(1)
        
        
def cleartmp(projectoutpath):
    rmfiles = [ "metadata.hash", "payload_unsign.bin", "metadata.sig", "payload.hash", "payload.sig", "payload.bin", "payload_properties.txt" ]
    for rmfile in rmfiles:
        os.remove(projectoutpath + rmfile)
        
        
        
def payloadzip(projectoutpath):
    output_zip = os.path.join(projectoutpath, "Payload.zip")
    with zipfile.ZipFile(output_zip, 'w', compression=zipfile.ZIP_STORED) as zf:
        zf.write(projectoutpath + "payload.bin", arcname=os.path.basename("payload.bin"))
        zf.write(projectoutpath + "payload_properties.txt", arcname=os.path.basename("payload_properties.txt"))
    shutil.copy(ebinner + 'module-CustomOTA_CA.zip', projectoutpath + 'CustomOTA_CA.zip')

    
def check_openssl():
    if shutil.which("openssl") is None:
        print("错误：未找到 openssl 命令。")
        print("请安装 OpenSSL 工具包后重试。")
        print("- Ubuntu/Debian: sudo apt install openssl")
        print("- CentOS/RHEL:   sudo yum install openssl")
        sys.exit(1)

def has_img_file(project):
    if not os.path.isdir(project):
        return False
    for item in os.listdir(project):
        item_path = os.path.join(project, item)
        if os.path.isfile(item_path) and item.lower().endswith('.img'):
            return True
    return False


class Tool:
    """
    Free Android Rom Tool
    """

    def __init__(self):
        self.pro = None

    def main(self):
        projects = {}
        pro = 0
        os.system('clear')
        print(" >\033[33m 此项目基于TIK打包工具  https://github.com/ColdWindScholar/TIK\n\033[0m")
        print(" >\033[33m Payload.bin打包   By: Time\033[0m")
        
        print("  --------------------------------------")
        for pros in os.listdir(LOCALDIR):
            if pros in ['bin', 'src'] or pros.startswith('.'):
                continue
            if os.path.isdir(o_path.join(LOCALDIR, pros)):
                pro += 1
                print(f"\n  [{pro}]  {pros}\n")
                projects[str(pro)] = pros
        print("  --------------------------------------")
        print("  [0]  新建项目   \033[31m[00]  删除项目\033[0m\033[33m   [88]  退出\033[0m\n")
        op_pro = input(" > 请输入项目序号:")
        if op_pro == '00':
            op_pro = input("  请输入要删除的项目序号: ")
            op_pro = op_pro.split() if " " in op_pro else [op_pro]
            for op in op_pro:
                if op in projects.keys():
                    if input(f"  确定删除 {projects[op]}？[1/0]") == '1':
                        rmdire(o_path.join(LOCALDIR, projects[op]))
                    else:
                        print("Undelete")
        elif op_pro == '0':
            projec = input("请输入项目名称:")
            if projec:
                if os.path.exists(o_path.join(LOCALDIR, projec)):
                    projec = f'{projec}_{time.strftime("%m%d%H%M%S")}'
                    print(f"  项目已经存在! 已重命名为:{projec}")
                    time.sleep(1)
                os.makedirs(o_path.join(LOCALDIR, projec))
                #self.pro = projec
                #self.project()
            else:
                print("输入错误!")
                time.sleep(1)
        elif op_pro == '88':
            #os.system('clear')
            print ("\n\033[33m感谢您使用TIK-Payload打包器。再见！\033[0m")
            sys.exit(0)
        elif op_pro.isdigit():
            if op_pro in projects.keys():
                self.pro = projects[op_pro]
                self.project()
        else:
            print("输入错误!")
            time.sleep(1)
        self.main()

    def project(self):
        project_dir = LOCALDIR + os.sep + self.pro
        os.system('clear')
        if not has_img_file(project_dir):
            print(f" 项目目录中似乎还没有img镜像文件！")
            time.sleep(3)
            return 1
        os.chdir(project_dir)
        inpayload(project_dir)

def inpayload(project):
    projectoutpath = project + os.sep + 'TI_out' + os.sep
    os.makedirs(projectoutpath, exist_ok=True)

    partname = []
    pimages = []
    out = projectoutpath + 'payload_unsign.bin'
    for sf in os.listdir(project):
        if sf.endswith('.img'):
            partname.append(sf.replace('.img', ''))
            pimages.append(f"{project}/{sf}")
            #print(f" Added Partition:{sf}")
    #time.sleep(1)
    os.system('clear')
    
    file_path = os.path.join(project, "parts_info.txt")
    if not os.path.exists(file_path):
        super_partition_groups = "qti_dynamic_partitions"
        supersize = 21474836480
        super_list = ["system", "odm", "product", "system_dlkm", "system_ext", "vendor", "vendor_dlkm"]
        with open(file_path, 'w', encoding='utf-8', newline='\n') as txt:
            txt.write(f"super_partition_groups={super_partition_groups}\n")
            txt.write(f"qti_dynamic_partitions_size={supersize}\n")
            txt.write(f"qti_dynamic_partitions_partition_list={' '.join(super_list)}\n")
    else:
        config = {}
        with open(file_path, 'r', encoding='utf-8') as txt:
            for line in txt:
                line = line.strip()
                if line and '=' in line:
                    key, value = line.split('=', 1)
                    config[key] = value
        super_partition_groups = config.get('super_partition_groups', '')
        supersize = int(config.get('qti_dynamic_partitions_size', 0))
        super_list = config.get('qti_dynamic_partitions_partition_list', '').split()
    timestamp = int(time.time())
    timestamps_str = ",".join([f"{name}:{timestamp}" for name in super_list])
    inparts = f"--partition_names={':'.join(partname)} --new_partitions={':'.join(pimages)}"
    print(f" 当前Super分区组名：{super_partition_groups}")
    print(f" 当前Super分区分区大小：{supersize}字节  --约{supersize / (1024 ** 3):.2f}GB")
    print(f" 当前Super逻辑分区表：{super_list}")
    input("\033[33m\n 这是一项费时费力不讨好的工作\n Super配置有误请停止程序并修改parts_info.txt\n 回车键开始打包bin固件\033[0m")
    packcmd = (
        f"{ebinner}delta_generator "
        f"--out_file={out} "
        f"{inparts} "
        f"--dynamic_partition_info_file={os.path.join(project, 'parts_info.txt')} "
        f"--partition_timestamps={timestamps_str} "
        f"--max_timestamp={timestamp} "
    )
    os.system(packcmd)
    if os.path.exists(out):
        print("\033[33mpayload_unsign.bin生成成功\033[0m")
    else:
        input("\033[31mpayload_unsign.bin生成失败\033[0m")
        sys.exit(1)

    cmd_hash(projectoutpath, out)
    cmd_sign(projectoutpath, out)
    payloadhash(projectoutpath, out)
    print("\033[33m正在打包Payload.zip!\033[0m")
    payloadzip(projectoutpath)
    cleartmp(projectoutpath)
    
    print("\033[33m已打包到：'TI_out/Payload.zip'\n\033[0m")
    input("")
    
if __name__ == '__main__':
    check_openssl()
    Tool().main()
    
    
    
    
    

    
    
    
    
    
