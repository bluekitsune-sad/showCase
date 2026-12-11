import { NextResponse, type NextRequest } from "next/server";
import { prisma } from "@/lib/db";

type Section = "collections" | "products" | "checkout";

async function recordExists(section: Section, key: string): Promise<boolean> {
  if (section === "products") {
    const product = await prisma.product.findUnique({
      where: { slug: key },
      select: { id: true },
    });
    return Boolean(product);
  }

  if (section === "checkout") {
    const order = await prisma.order.findUnique({
      where: { orderNumber: key },
      select: { id: true },
    });
    return Boolean(order);
  }

  const collection = await prisma.collection.findUnique({
    where: { slug: key },
    select: { id: true },
  });
  return Boolean(collection);
}

export async function proxy(request: NextRequest) {
  const match = /^\/(collections|products|checkout)\/([^/]+)\/?$/.exec(
    request.nextUrl.pathname,
  );
  if (!match) {
    return NextResponse.next();
  }

  const section = match[1] as Section;
  let key: string;
  try {
    key = decodeURIComponent(match[2]);
  } catch {
    return NextResponse.next();
  }

  if (await recordExists(section, key)) {
    return NextResponse.next();
  }

  const url = request.nextUrl.clone();
  url.pathname = "/_not-found";
  url.search = "";
  return NextResponse.rewrite(url);
}

export const config = {
  matcher: ["/collections/:path*", "/products/:path*", "/checkout/:path*"],
};
