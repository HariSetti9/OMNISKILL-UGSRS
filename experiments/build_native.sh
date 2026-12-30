D=$(python -c 'import mujoco;print(mujoco.__path__[0])')
g++ -O3 -shared -fPIC -I$D/include c.cpp $D/libmujoco.so.4.2.0 -o c.so
