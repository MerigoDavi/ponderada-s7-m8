from setuptools import find_packages, setup

package_name = 'cg_solver'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Davi',
    maintainer_email='davi.ferreira@sou.inteli.edu.br',
    description='Navegacao no labirinto do Culling Games',
    license='MIT',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'parte1 = cg_solver.parte1:main',
            'parte2 = cg_solver.parte2:main',
        ],
    },
)
