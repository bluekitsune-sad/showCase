import { NextResponse, type NextRequest } from "next/server";
import { prisma } from "@/lib/db";

export async function proxy(request: NextRequest) {
  const match = /^\/(collections|products)\/([^/]+)\/?$/.exec(
    request.nextUrl.pathname,
  );
  if (!match) {
    return NextResponse.next();
  }

  const section = match[1];
  let slug: string;
  try {
    slug = decodeURIComponent(match[2]);
  } catch {
    return NextResponse.next();
  }

  const record =
    section === "products"
      ? await prisma.product.findUnique({
          where: { slug },
          select: { id: true },
        })
      : await prisma.collection.findUnique({
          where: { slug },
          select: { id: true },
        });

  if (record) {
    return NextResponse.next();
  }

  const url = request.nextUrl.clone();
  url.pathname = "/_not-found";
  url.search = "";
  return NextResponse.rewrite(url);
}

export const config = {
  matcher: ["/collections/:path*", "/products/:path*"],
};
