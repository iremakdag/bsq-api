#ifndef BSQ_H
# define BSQ_H

# include <fcntl.h>
# include <unistd.h>
# include <stdlib.h>

typedef struct s_map
{
	char	**map;
	int		line;
	int		col;
	char	empty;
	char	obstacle;
	char	full;
}	t_map;

typedef struct s_square
{
	int	x;
	int	y;
	int	size;
}	t_square;

typedef struct s_point
{
	int	x;
	int	y;
}	t_point;

typedef struct s_buf
{
	char	*data;
	int		len;
	int		capasitty;
}	t_buf;

int			ft_strlen(char *str);
void		ft_putstr(char *str);
int			ft_is_printable(char c);
int			ft_parse_nbr(char *str, int len);
void		free_map(t_map *map);
char		*read_all(int fd);
int			parse_header(char *basic_map, t_map *map);
int			validate_and_build_map(char *body, t_map *map);
t_point		*find_forbiden_point(t_map *map);
int			is_in_forbiden_list(t_square square, t_point *forbiden_list);
t_square	find_square(t_map *map);
void		write_solve(t_map *map, t_square square);
void		print_error(void);
void		process_fd(int fd);

#endif
