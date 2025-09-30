from setuptools import find_packages, setup
import os
from glob import glob

package_name = 'multimodal_audio_master'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        # 👇 Esto instala todos los .py de launch/
        (os.path.join('share', package_name, 'launch'), glob('launch/*.py')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='pablo',
    maintainer_email='paezemo@gmail.com',
    description='TODO: Package description',
    license='TODO: License declaration',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'audio_receive_save = multimodal_audio_master.audio_receive_save:main',
            'audio_send_file = multimodal_audio_master.audio_send_file:main',
            'audio_llm_bridge = multimodal_audio_master.audio_llm_bridge:main',
        ],
    },
)

