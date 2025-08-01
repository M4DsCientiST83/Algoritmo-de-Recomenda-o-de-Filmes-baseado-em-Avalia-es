import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"

const movieDetails = [
  {
    title: "The Grand Budapest Hotel",
    year: 2014,
    director: "Wes Anderson",
    genre: "Comedy/Adventure",
    letterboxdRating: 4.1,
  },
  {
    title: "Superbad",
    year: 2007,
    director: "Greg Mottola",
    genre: "Comedy",
    letterboxdRating: 3.7,
  },
  {
    title: "Knives Out",
    year: 2019,
    director: "Rian Johnson",
    genre: "Comedy/Mystery",
    letterboxdRating: 4.2,
  },
  {
    title: "What We Do in the Shadows",
    year: 2014,
    director: "Taika Waititi",
    genre: "Comedy/Horror",
    letterboxdRating: 4.0,
  },
  {
    title: "The Nice Guys",
    year: 2016,
    director: "Shane Black",
    genre: "Comedy/Crime",
    letterboxdRating: 3.9,
  },
  {
    title: "Hunt for the Wilderpeople",
    year: 2016,
    director: "Taika Waititi",
    genre: "Comedy/Adventure",
    letterboxdRating: 4.0,
  },
  {
    title: "Game Night",
    year: 2018,
    director: "John Francis Daley",
    genre: "Comedy/Crime",
    letterboxdRating: 3.4,
  },
  {
    title: "Booksmart",
    year: 2019,
    director: "Olivia Wilde",
    genre: "Comedy",
    letterboxdRating: 3.8,
  },
]

export function MovieInfo() {
  return (
    <Card>
      <CardHeader>
        <CardTitle>Filmes de Comédia</CardTitle>
      </CardHeader>
      <CardContent>
        <div className="grid gap-3">
          {movieDetails.map((movie, index) => (
            <div key={index} className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
              <div className="flex-1">
                <div className="font-semibold text-sm">{movie.title}</div>
                <div className="text-xs text-gray-600">
                  {movie.director} • {movie.year}
                </div>
              </div>
              <div className="flex items-center gap-2">
                <Badge variant="outline" className="text-xs">
                  {movie.genre}
                </Badge>
                <div className="text-sm font-medium text-blue-600">{movie.letterboxdRating}★</div>
              </div>
            </div>
          ))}
        </div>
        <div className="mt-3 text-xs text-gray-500">Avaliações médias do Letterboxd</div>
      </CardContent>
    </Card>
  )
}
