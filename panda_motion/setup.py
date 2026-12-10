from setuptools import find_packages, setup

package_name = 'panda_motion'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='him',
    maintainer_email='himanshulohakare4@gmail.com',
    description='TODO: Package description',
    license='TODO: License declaration',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
            'joint_wave_publisher = panda_motion.joint_wave_publisher:main',
            'joint_monitor = panda_motion.joint_monitor:main',
            'ownjoint_wave_pub = panda_motion.ownjoint_wave_pub:main',
        ],
    },
)
